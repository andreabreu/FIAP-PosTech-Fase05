from pathlib import Path

from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from copilot.rag import NOT_FOUND, answer, build_index

MANUAL = Path(__file__).resolve().parents[1] / "data" / "manual" / "router_manual.pdf"


def test_low_score_refuses_without_calling_the_llm():
    index = build_index(MANUAL, DeterministicFakeEmbedding(size=32))
    llm = FakeListChatModel(responses=["should not be used"])
    result = answer("How do I bake bread?", index, llm, min_score=1.1)
    assert result.text == NOT_FOUND
    assert result.grounded is False
    assert llm.i == 0


def test_accepted_question_returns_the_llm_text_and_pages():
    index = build_index(MANUAL, DeterministicFakeEmbedding(size=32))
    llm = FakeListChatModel(responses=["Hold the reset button for 10 seconds."])
    result = answer("How do I factory reset the router?", index, llm, min_score=-1.0)
    assert result.text == "Hold the reset button for 10 seconds."
    assert result.grounded is True
    assert result.sources
    assert all(page >= 1 for page in result.sources)
