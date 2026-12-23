# Plano de ação

Cada fase termina com algo que dá para rodar e conferir. O passo a passo está em [tarefas.md](tarefas.md).

| Fase | Resultado | Tarefa |
|---|---|---|
| 1. Ambiente | Dependências instaladas e banco no ar | T1 |
| 2. Ingestão | PDF gravado no banco, 67 chunks | T2 |
| 3. Busca | Uma pergunta respondida pela chain | T3 |
| 4. Chat | Várias perguntas em sequência no terminal | T4 |
| 5. Entrega | Critérios de aceite conferidos e README final | T5 |

A ordem importa: a busca só pode ser testada com o banco preenchido, e o chat só chama a busca.

## Riscos previstos e o que aconteceu

| Risco | Resultado |
|---|---|
| O modelo recusar perguntas sobre o ano de fundação, porque quase nenhum chunk traz os nomes das colunas | Não aconteceu: ele respondeu 2025 para a SuperTechIABrazil |
| A API responder 429 na camada gratuita | Aconteceu em toda ingestão: o PDF passa do limite de tokens por minuto. A ingestão espera e continua ([ADR-001](adrs/ADR-001-modelos-gemini.md)) |
| A rede cair no meio de uma chamada | Não estava previsto e aconteceu: o chat ficou minutos parado. Toda chamada passou a ter tempo limite |
| O container `postgres_rag` ou a porta 5432 já estarem em uso por outro projeto | O README diz como resolver |
| Alguém esperar resposta certa para "qual a maior empresa?" | O limite está no README e em [produto.md](contexto/produto.md) |
