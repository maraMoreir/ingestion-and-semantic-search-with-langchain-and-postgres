# ADR-001: Gemini para embeddings e respostas

- Status: Aceito
- Data: 22/12/2026

## Contexto

O enunciado aceita OpenAI ou Gemini e pede que os modelos sejam conferidos na documentação atual. O `.env.example` do template sugere `models/embedding-001`, que o Google desligou em 30/10/2025.

## Decisão

- Embeddings: `gemini-embedding-001`, com as 3.072 dimensões padrão.
- Respostas: `gemini-3.5-flash-lite`, sem passar `temperature`.
- Os nomes dos modelos ficam no `.env`, sem valor padrão no código.

## Por quê

- Os dois têm camada gratuita, e ela basta para o desafio inteiro: 67 textos na ingestão e duas chamadas por pergunta (uma de embedding, uma de resposta).
- O Google não prevê desligar o `gemini-embedding-001` antes de 14/05/2028, e não anunciou data para o `gemini-3.5-flash-lite`.

## Alternativas

- **`gemini-embedding-2`**: é mais novo, mas não aceita o campo `task_type` e espera que a tarefa venha escrita no próprio texto. A versão 4.6.1 do `langchain-google-genai` continua enviando o campo e não escreve esse prefixo, então o projeto teria que fazer isso.
- **OpenAI**: também atende ao enunciado. Ficou de fora porque a camada gratuita do Gemini já basta para este volume.
- **Os dois provedores, com troca por variável**: dobra dependências e testes. Trocar de provedor já exigiria refazer a ingestão.

## Consequências

- O `gemini-3.5-flash-lite` ignora `temperature`, e a biblioteca emite um aviso quando ele é passado. A mesma pergunta pode receber textos diferentes; quem evita a invenção de dados é o prompt.
- Trocar o modelo de embedding exige rodar a ingestão de novo, porque os vetores de modelos diferentes não são comparáveis. A busca confere isso ([ADR-003](ADR-003-recriar-colecao.md)).
- Na camada gratuita, o Google pode usar o que for enviado para melhorar os produtos dele. Não use essa configuração com documentos confidenciais.
- Na camada gratuita, a ingestão não cabe em um minuto: o PDF gera 30.219 tokens e o limite é 30.000. Por isso `ingest.py` envia lotes de 20 chunks e, quando a cota acaba, espera 60 segundos e repete só o lote que faltou. Na camada paga essa espera não acontece.

## Fontes

Consultadas em 22/12/2026: [modelos](https://ai.google.dev/gemini-api/docs/models), [desativações](https://ai.google.dev/gemini-api/docs/deprecations), [embeddings](https://ai.google.dev/gemini-api/docs/embeddings) e [preços](https://ai.google.dev/gemini-api/docs/pricing). O comportamento da biblioteca foi conferido no código do pacote instalado.
