# Checklist da entrega (Datathon, Fase 5)

- [x] `uv sync` e a API sobe com `uvicorn copilot.asgi:app`
- [ ] `/chat` responde só com base no PDF e bloqueia prompt inseguro
- [x] Relatório Evidently gerado em `reports/drift_report.html`
- [x] Docker builda e sobe a API
- [x] README com nuvem e LGPD preenchido
- [ ] Vídeo de 5 min publicado e linkado no README

O `/chat` com o LLM real depende do endpoint e dos deployments no `.env`. O bloqueio de prompt inseguro já responde sem o LLM.
