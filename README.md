# Datathon — Fase 5 (Advanced Generative AI Deployment)

**Copilot de Suporte**: triagem de chamados com modelo clássico, detecção de drift e uma API `/chat` com RAG sobre um manual em PDF, com guardrails.

Dupla: André Abreu e Elizandra Monteiro.

Prazo: **29/01/2027, 23h59**.

## Dataset

Treino no dataset público `Tobi-Bueck/customer-support-tickets`, revisão `ddf1c81a5475992c4fa6752bf1e8b4e31f07bbeb`, só tickets em inglês e nas filas mapeadas para as três classes. Licença CC-BY-NC-4.0, uso acadêmico.

## Métricas do classificador

| Modelo | Acurácia | F1 macro |
|---|---|---|
| LinearSVC | 0.826 | 0.803 |
| LogisticRegression | 0.762 | 0.737 |

O modelo salvo é o LinearSVC. As duas runs ficam no experimento `triage` do MLflow local.

## Drift

Relatório de drift: `reports/drift_report.html`. O script degrada os textos de referência (gíria, erro de digitação e corte) e o Evidently compara `chars`, `words`, `oov_ratio` e `category`.
