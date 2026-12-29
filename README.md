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

## Nuvem

Desenho de referência na Azure:

- A API sobe em Azure Container Apps, com autoscale pela quantidade de requisições.
- A chave do Azure OpenAI fica no Key Vault. O container recebe a identidade gerenciada, sem chave na imagem.
- O índice do manual pode sair da memória e ir para o Azure AI Search quando houver mais de um manual.
- Logs de categoria, latência e bloqueio de guardrail vão para o Azure Monitor. O texto do chamado fica de fora.
- O recurso do Azure OpenAI fica numa região definida pela dupla, e o README da entrega registra essa região quando o deployment existir.

## LGPD

- Finalidade: triagem do chamado e resposta técnica com base no manual.
- Minimização: o classificador usa só o texto. Nome, documento e contato não são campos da API.
- Mascaramento: e-mail, CPF, telefone, cartão e IP são trocados por marcadores antes do LLM.
- Log: não grava o texto do chamado.
- Retenção: o protótipo não persiste chamados. Em produção, a retenção seria o prazo do atendimento e depois o descarte.
- Limite: o mascaramento é regex. Nome próprio e endereço sem padrão fixo podem passar.
- Transferência: se o deployment do Azure OpenAI ficar fora do Brasil, o texto mascarado sai do país. A base legal e o aviso ao titular precisam cobrir essa transferência.
