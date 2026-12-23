# Ingestão e busca semântica com LangChain e Postgres

Desafio do MBA em IA da Full Cycle: ler `document.pdf`, gravar os trechos como vetores no PostgreSQL (pgvector) e responder perguntas no terminal usando só o conteúdo do PDF.

## Como trabalhar aqui

1. Leia `State.local.md` para saber onde o trabalho parou. Se ele não existir, veja o que falta em `docs/tarefas.md`.
2. Leia só os documentos que a tarefa lista. Não carregue `docs/` inteira.
3. Ao terminar, marque os itens da tarefa e atualize `State.local.md`.

Use um chat por tarefa.

## O que não pode mudar

Vem do enunciado e vale mais que qualquer preferência de código:

- Chunks de 1000 caracteres com overlap de 150, e busca com `k=10`.
- O texto de `PROMPT_TEMPLATE` em `src/search.py`, incluindo a frase "Não tenho informações necessárias para responder sua pergunta."
- A estrutura: `src/ingest.py`, `src/search.py` e `src/chat.py`; na raiz, `docker-compose.yml`, `requirements.txt`, `.env.example`, `document.pdf` e `README.md`.
- Os comandos, rodados da raiz: `docker compose up -d`, `python src/ingest.py` e `python src/chat.py`.

## Armadilhas já confirmadas

- Não use `pre_delete_collection=True` em `open_store()`. O chat também passa por ali e apagaria a base ao abrir. Quem recria a coleção é `ingest.py`, depois de gerar todos os vetores (ADR-003).
- Não passe `ids` fixos como `doc-0` para `add_documents`: o ID é único no banco inteiro, não por coleção (ADR-003).
- Não passe `temperature` para o `gemini-3.5-flash-lite`: o modelo ignora e a biblioteca emite um aviso (ADR-001).
- O score de `similarity_search_with_score` é distância: quanto menor, mais parecido.
- Nos embeddings, `timeout` em `request_options` ou `client_args` é ignorado. O tempo limite vem do cliente trocado em `open_store()`.
- Na camada gratuita, a ingestão passa da cota por minuto e espera 60 segundos. Não é travamento (ADR-001).

## Decisões

Siga os ADRs. Para fazer diferente, mude o ADR antes do código.

| ADR | Decisão |
|---|---|
| [001](docs/adrs/ADR-001-modelos-gemini.md) | Gemini para embeddings e respostas |
| [002](docs/adrs/ADR-002-pgvector.md) | Classe `PGVector`, mesmo marcada como obsoleta |
| [003](docs/adrs/ADR-003-recriar-colecao.md) | Recriar a coleção a cada ingestão |
| [004](docs/adrs/ADR-004-chain-fixa.md) | Chain com passos fixos, sem agente |
| [005](docs/adrs/ADR-005-sem-historico.md) | Cada pergunta é independente, sem histórico |
| [006](docs/adrs/ADR-006-dependencias.md) | Só dependências diretas, com versões fixas |

## Onde está cada coisa

| Preciso de | Arquivo |
|---|---|
| Enunciado original | `docs/contexto/desafio.md` |
| Critérios de aceite e limites conhecidos | `docs/contexto/produto.md` |
| Fluxo, versões, variáveis e números do PDF | `docs/contexto/tecnico.md` |
| Como as bibliotecas se comportam | `docs/libs/` |
| Padrões de código, bibliotecas e segredos | `docs/guidelines.md` |
| Fases e riscos | `docs/plano-de-acao.md` |
