# ADR-003: Recriar a coleção a cada ingestão

- Status: Aceito
- Data: 22/12/2026

## Contexto

A ingestão vai rodar mais de uma vez: nos testes, ao trocar o PDF e ao trocar o modelo de embedding. Testamos o que acontece no `langchain-postgres` 0.0.19, com e sem IDs fixos (`doc-0`, `doc-1`...):

| Situação | Resultado |
|---|---|
| IDs fixos e PDF novo com menos chunks | Sobram chunks do PDF antigo |
| IDs fixos e duas coleções no mesmo banco | Os chunks com ID repetido sobrescrevem os da primeira coleção e não aparecem na segunda, porque o ID é único no banco inteiro |
| Sem IDs e sem recriar | Chunks duplicados a cada execução |
| Outro modelo, com outra dimensão, sem recriar | A ingestão passa sem erro e a busca falha com `different vector dimensions` |
| Outro modelo, com a mesma dimensão, sem reingerir | Nada falha, mas a busca compara vetores que não são comparáveis. É o caso de `gemini-embedding-001` e `gemini-embedding-2`, os dois com 3.072 dimensões |

O enunciado prevê que trocar de modelo faz a ingestão falhar. Isso só acontece quando a dimensão é declarada ao criar a tabela (`embedding_length`), e por padrão ela não é.

## Decisão

1. A ingestão gera todos os vetores primeiro. Só depois apaga a coleção, recria e grava, sem `ids`.
2. Cada chunk leva nos metadados o modelo que gerou o vetor (`embedding_model`), e a busca filtra por ele. Se o modelo do `.env` mudou desde a última ingestão, o chat pede para rodar a ingestão de novo em vez de responder errado.

## Alternativas

- **`pre_delete_collection=True`**: é mais curto, mas apaga a coleção antes de chamar a API. Uma falha de cota deixaria o banco vazio.
- **IDs fixos com o nome da coleção no prefixo**: resolve a colisão, mas não os chunks que sobram.
- **Apagar o volume do Docker**: resolve tudo, mas é manual e leva junto as outras coleções do banco.
- **Gravar só o que mudou** (Indexing API do LangChain): vale para bases grandes; aqui são 67 textos.

## Consequências

- Para o PDF do desafio, a ingestão termina sempre com 67 chunks, não importa quantas vezes rode.
- Se a API falhar, a base anterior continua funcionando.
- As outras coleções do mesmo banco não são afetadas.
- Cada execução gera todos os embeddings de novo.
