# Contexto técnico

## Fluxo

```mermaid
flowchart LR
    subgraph ingestao["Ingestão (src/ingest.py)"]
        pdf["document.pdf"] --> split["Chunks de 1000, overlap 150"] --> emb["Embedding de cada chunk"]
    end
    emb --> db[("PostgreSQL + pgvector")]
    subgraph consulta["Pergunta (src/chat.py e src/search.py)"]
        perg["Pergunta"] --> embp["Embedding da pergunta"] --> busca["10 chunks mais próximos"] --> prompt["Prompt"] --> llm["Gemini"] --> resp["Resposta"]
    end
    db --> busca
```

## Responsabilidade de cada arquivo

| Arquivo | Faz |
|---|---|
| `src/ingest.py` | Lê o PDF, divide, gera os embeddings e recria a coleção. É o único que grava ou apaga chunks. |
| `src/search.py` | `open_store()` confere as variáveis e abre a coleção. A ingestão usa a mesma função, para os dois lados terem sempre o mesmo modelo e a mesma coleção. `search_prompt()` devolve a chain que recebe a pergunta e devolve o texto da resposta. Se não conseguir iniciar, imprime o motivo e devolve `None`, como o `chat.py` do template espera. |
| `src/chat.py` | Lê perguntas, chama a chain e imprime as respostas. Não conhece banco nem modelo. |

A chain é `retrieve | prompt | llm | StrOutputParser()`. `retrieve` recebe a pergunta, busca os 10 trechos e devolve as duas chaves do `PROMPT_TEMPLATE`, `contexto` e `pergunta`. Se a busca não trouxer nada, ela gera um erro. Sem isso, um banco vazio passaria despercebido, porque o modelo responderia a frase padrão para tudo.

## Versões

| Item | Versão |
|---|---|
| Python | 3.11 ou mais novo |
| Banco | `pgvector/pgvector:pg17`, do `docker-compose.yml` do template |
| Embeddings | `gemini-embedding-001`, 3.072 dimensões |
| Modelo de resposta | `gemini-3.5-flash-lite` |
| Pacotes Python | Lista no [ADR-006](../adrs/ADR-006-dependencias.md) |

## Variáveis de ambiente

Os nomes são os do template. `GOOGLE_LLM_MODEL` é nova: o template não previa o modelo de resposta.

| Variável | Valor no `.env.example` |
|---|---|
| `GOOGLE_API_KEY` | vazio |
| `GOOGLE_EMBEDDING_MODEL` | `gemini-embedding-001` |
| `GOOGLE_LLM_MODEL` | `gemini-3.5-flash-lite` |
| `DATABASE_URL` | `postgresql+psycopg://postgres:postgres@localhost:5432/rag` |
| `PG_VECTOR_COLLECTION_NAME` | `desafio_ingestao_busca` |
| `PDF_PATH` | `document.pdf` |

O `.env.example` do template trazia `models/embedding-001`, que o Google desligou em 30/10/2025. Por isso o valor mudou.

## Números medidos no PDF

Medidos em 22/12/2026 com `PyPDFLoader` e `RecursiveCharacterTextSplitter(1000, 150)`:

- 34 páginas e 1.001 empresas, em ordem alfabética e sem nome repetido.
- 67 chunks, de 429 a 999 caracteres, com cerca de 16 empresas cada.
- Nenhum chunk atravessa páginas, porque o loader devolve um documento por página.
- Os nomes das colunas aparecem só no primeiro chunk.
- 30.219 tokens no total, enviados em 4 lotes de até 20 chunks.

## Como foi testado

Em 22/12/2026, no Windows com Python 3.14:

- **Com o Gemini real e o banco do `docker-compose.yml`:** duas ingestões seguidas, com 67 chunks nas duas, os critérios de aceite de [produto.md](produto.md) e uma chave inválida.
- **Com a API simulada, para provocar falhas:** variável faltando, banco fora do ar, vazio ou reiniciado no meio da conversa, PDF inexistente ou sem texto, cota esgotada na ingestão e no chat, API que não responde, troca do modelo de embedding com e sem nova ingestão, Ctrl+C e fim da entrada.

No Linux e no macOS, só a lista de pacotes foi conferida ([ADR-006](../adrs/ADR-006-dependencias.md)). O repositório não traz testes automatizados.
