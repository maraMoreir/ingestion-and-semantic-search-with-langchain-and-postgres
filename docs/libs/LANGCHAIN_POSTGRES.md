# langchain-postgres 0.0.19

Só o que o projeto usa, conferido em 22/12/2026 no código do pacote e em testes. Para o resto, consulte o Context7 (`/langchain-ai/langchain-postgres`).

## Abrir: `PGVector(...)`

- O construtor já conecta e cria a extensão, as tabelas e a coleção. Se o banco estiver fora do ar, o erro aparece aqui, como `Exception: Failed to create vector extension: ...`.
- `connection` usa o formato `postgresql+psycopg://usuario:senha@host:porta/banco`. O pacote trabalha com o psycopg 3.
- `pre_delete_collection=True` apaga a coleção já no construtor. O projeto não usa (ver [ADR-003](../adrs/ADR-003-recriar-colecao.md)).

## Gravar

- `delete_collection()` apaga a coleção com todos os chunks, e `create_collection()` a cria vazia. As outras coleções ficam intactas.
- `add_embeddings(texts, embeddings, metadatas)` grava vetores já calculados. `add_documents(documents)` calcula e grava na mesma chamada.
- Sem `ids`, cada chunk recebe um UUID novo. Com `ids`, um ID que já existe tem texto, vetor e metadados substituídos, mas continua na coleção antiga: o ID é único no banco inteiro.

## Buscar: `similarity_search_with_score(query, k=10, filter={...})`

- Devolve uma lista de pares `(Document, score)`, do mais próximo para o mais distante.
- O score é a distância de cosseno: 0 significa idêntico, e valores maiores são menos parecidos.
- `filter` compara com os metadados do chunk antes de calcular a distância.
- Se nada passar no filtro, ou se a coleção estiver vazia, devolve `[]`, sem erro.

## Conferir o que há no banco

```bash
docker exec postgres_rag psql -U postgres -d rag -c "SELECT c.name, count(e.id) FROM langchain_pg_collection c LEFT JOIN langchain_pg_embedding e ON e.collection_id = c.uuid GROUP BY c.name;"
```
