# langchain-google-genai 4.6.1

Só o que o projeto usa, conferido em 22/12/2026 no código do pacote, na documentação do Gemini e em chamadas reais. A chave vem de `GOOGLE_API_KEY`.

## `GoogleGenerativeAIEmbeddings(model=...)`

- Não precisa passar `task_type`: por padrão, documentos vão como `RETRIEVAL_DOCUMENT` e perguntas como `RETRIEVAL_QUERY`.
- `embed_documents` é tudo ou nada: se um lote falhar, os vetores dos anteriores se perdem. Por isso a ingestão chama o método uma vez por lote de 20.
- Falhas da API viram `GoogleGenerativeAIError`, e não há nova tentativa automática.
- Por padrão não há tempo limite: se a rede cair no meio da chamada, o terminal fica parado por minutos. `request_options` e `client_args` aceitam um `timeout`, mas ele é ignorado. O que funciona é trocar o cliente: `embeddings.client = genai.Client(http_options={"timeout": 30_000})`, em milissegundos.
- Esse cliente usa a versão `v1` da API, e o do LangChain usa `v1beta`. O vetor é praticamente o mesmo nas duas (cosseno de 0,9999).

## `ChatGoogleGenerativeAI(model=...)`

- O `gemini-3.5-flash-lite` usa amostragem fixa. `temperature`, `top_p` e `top_k` são descartados com um `UserWarning`. Por isso o projeto não passa nenhum deles.
- `max_retries` vale 6 por padrão. Com a cota esgotada, isso deixa o chat mais de 30 segundos parado. O projeto usa 3, que dá cerca de 5 segundos.
- `timeout` é em segundos e vale para cada tentativa. Sem ele, também não há limite.
- Na chain, `StrOutputParser()` transforma a resposta em texto. Fora dela, use `.text`.

## Cotas da camada gratuita

Lidas nas mensagens de erro da API em 22/12/2026, para `gemini-embedding-001`:

| Limite por minuto | Valor | Uma ingestão do PDF usa |
|---|---|---|
| Textos | 100 | 67 |
| Tokens | 30.000 | 30.219 |

Quando a cota acaba, o erro traz `RESOURCE_EXHAUSTED` no texto.

## Situação dos modelos

| Modelo | Situação em 22/12/2026 |
|---|---|
| `gemini-embedding-001` | Ativo, sem desligamento antes de 14/05/2028 |
| `gemini-embedding-2` | Ativo, mas pede a tarefa escrita no texto (ver [ADR-001](../adrs/ADR-001-modelos-gemini.md)) |
| `embedding-001` | Desligado em 30/10/2025 |
| `gemini-3.5-flash-lite` | Estável, sem data de desligamento |

Confira de novo em [desativações](https://ai.google.dev/gemini-api/docs/deprecations) antes de trocar de modelo.
