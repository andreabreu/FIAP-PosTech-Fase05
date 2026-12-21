import logging
from collections.abc import Callable

from fastapi import FastAPI, HTTPException

from copilot.config import get_settings
from copilot.guardrails import check_input
from copilot.privacy import mask_pii
from copilot.rag import Answer, build_index, make_clients
from copilot.schemas import Ticket
from copilot.train import load_model

logger = logging.getLogger("copilot")


def create_app(model, rag: Callable[[str], Answer] | None) -> FastAPI:
    app = FastAPI(title="Copilot de Suporte")

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.post("/predict")
    def predict(ticket: Ticket) -> dict:
        category = str(model.predict([ticket.text])[0])
        return {"category": category}

    @app.post("/chat")
    def chat(ticket: Ticket) -> dict:
        reason = check_input(ticket.text)
        if reason:
            return {
                "category": None,
                "answer": None,
                "sources": [],
                "blocked_reason": reason,
            }

        category = str(model.predict([ticket.text])[0])
        if category != "technical":
            return {
                "category": category,
                "answer": None,
                "sources": [],
                "blocked_reason": None,
            }

        if rag is None:
            raise HTTPException(status_code=503, detail="RAG is unavailable")

        masked = mask_pii(ticket.text)
        logger.info("chat category=%s chars=%s", category, len(masked))
        try:
            result = rag(masked)
        except Exception as exc:
            logger.exception("rag failed")
            raise HTTPException(status_code=503, detail="RAG is unavailable") from exc

        return {
            "category": category,
            "answer": result.text,
            "sources": result.sources,
            "blocked_reason": None,
        }

    return app


def _load_rag() -> Callable[[str], Answer] | None:
    settings = get_settings()
    if not settings.manual_path.exists():
        return None
    try:
        embeddings, llm = make_clients(settings)
        index = build_index(settings.manual_path, embeddings)
    except Exception:
        logger.exception("rag startup failed")
        return None

    def _rag(question: str) -> Answer:
        from copilot.rag import answer

        return answer(question, index, llm, settings.rag_min_score)

    return _rag


def _load_app() -> FastAPI:
    settings = get_settings()
    model = load_model(settings.model_path)
    return create_app(model, _load_rag())


app = None


def get_app() -> FastAPI:
    global app
    if app is None:
        app = _load_app()
    return app
