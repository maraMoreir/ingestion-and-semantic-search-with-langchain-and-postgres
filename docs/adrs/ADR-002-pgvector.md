# ADR-002: Classe `PGVector` como vector store

- Status: Aceito
- Data: 22/12/2026

## Contexto

O enunciado exige PostgreSQL com pgvector e recomenda `from langchain_postgres import PGVector`. Só que o pacote marca `PGVector` como obsoleta desde a versão 0.0.14 e recomenda `PGVectorStore` no lugar.

## Decisão

Usar `PGVector`, com `langchain-postgres` fixado em 0.0.19.

## Por quê

- É a classe que o enunciado cita, junto com `similarity_search_with_score(query, k=10)`.
- A vantagem anunciada da `PGVectorStore` é desempenho e gestão das tabelas, o que não faz diferença com 67 vetores.
- Com a versão fixa, uma atualização não remove a classe de surpresa.

## Alternativas

- **`PGVectorStore`**: é o caminho recomendado para projeto novo. Exige criar o engine e a tabela, com a dimensão do vetor, antes de gravar, e se afasta do que o enunciado recomenda.
- **Outro banco vetorial**: o enunciado não permite.

## Consequências

- Atualizar o `langchain-postgres` exige conferir antes se `PGVector` ainda existe.
- Migrar depois é barato: a classe só aparece em `open_store()`, em `src/search.py`, e o banco pode ser refeito a partir do PDF.
- O comportamento que afeta o código está em [LANGCHAIN_POSTGRES.md](../libs/LANGCHAIN_POSTGRES.md).

## Fontes

[README do langchain-postgres](https://github.com/langchain-ai/langchain-postgres), consultado em 22/12/2026.
