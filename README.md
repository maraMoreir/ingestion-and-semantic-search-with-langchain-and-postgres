# Ingestão e busca semântica com LangChain e Postgres

Programa de linha de comando que lê um PDF, guarda o conteúdo como vetores no PostgreSQL (pgvector) e responde perguntas usando só o que está no PDF.

É o desafio do MBA em IA da Full Cycle, feito a partir do [template oficial](https://github.com/devfullcycle/mba-ia-desafio-ingestao-busca).

## Exemplo

Respostas reais do programa, com o PDF do desafio:

```
PERGUNTA: Qual o faturamento da Empresa SuperTechIABrazil?
RESPOSTA: R$ 10.000.000,00

---

PERGUNTA: Em que ano a SuperTechIABrazil foi fundada?
RESPOSTA: A SuperTechIABrazil foi fundada no ano de 2025.

---

PERGUNTA: Quantos clientes temos em 2024?
RESPOSTA: Não tenho informações necessárias para responder sua pergunta.
```

## Como executar

Você precisa de Python 3.11 ou mais novo, Docker e uma [chave da API do Gemini](https://ai.google.dev/gemini-api/docs/api-key). A camada gratuita basta.

1. Clone o repositório. O nome da pasta no fim do comando é necessário: o nome do repositório começa com hífen, e o `cd` o confundiria com uma opção.

   ```bash
   git clone https://github.com/maraMoreir/-ingestion-and-semantic-search-with-langchain-and-postgres.git ingestao-busca
   cd ingestao-busca
   ```

2. Crie e ative o ambiente virtual.

   Linux ou macOS:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   Windows (PowerShell):

   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

3. Instale as dependências. Pode levar alguns minutos.

   ```bash
   pip install -r requirements.txt
   ```

4. Copie `.env.example` para `.env` e preencha `GOOGLE_API_KEY`.

5. Suba o banco, faça a ingestão e abra o chat.

   ```bash
   docker compose up -d
   python src/ingest.py
   python src/chat.py
   ```

Na camada gratuita, a ingestão leva cerca de um minuto e meio e avisa quando para à espera da cota. Ao terminar, mostra `67 chunks gravados na coleção desafio_ingestao_busca.` Ela só precisa rodar de novo se o PDF ou o modelo de embedding mudar.

### Se algo der errado

| O que aparece | O que fazer |
|---|---|
| `The container name "/postgres_rag" is already in use` ou `port is already allocated` | Outro projeto usa o mesmo nome ou a mesma porta. Rode `docker compose down` na pasta dele. Não use `-v`, que apaga os dados. |
| O PowerShell não deixa rodar `Activate.ps1` | Rode `Set-ExecutionPolicy -Scope Process RemoteSigned` e tente de novo. Vale só para a janela aberta. |
| `DeprecationWarning` sobre `langchain-community` na ingestão | Nada. O pacote será descontinuado, mas é o que o enunciado recomenda para ler o PDF. |

## Como funciona

- `src/ingest.py` divide o PDF em 67 trechos de até 1000 caracteres, com 150 de sobreposição, gera um vetor para cada um com o Gemini e grava no banco.
- `src/chat.py` recebe a pergunta. `src/search.py` a transforma em vetor, busca os 10 trechos mais próximos e os envia ao Gemini com a regra de responder só com o que está ali.

## Limites

- **Perguntas sobre a lista inteira podem sair erradas.** O PDF tem 1.001 empresas e o modelo só vê 10 trechos por pergunta, cerca de 15% delas. "Qual o faturamento da empresa X?" funciona; "Qual empresa tem o maior faturamento?" não é confiável.
- **O chat não lembra das perguntas anteriores.** Repita o nome da empresa em cada uma.

## Documentação

| Documento | Conteúdo |
|---|---|
| [Enunciado](docs/contexto/desafio.md) | O que o desafio pede |
| [Produto](docs/contexto/produto.md) | O que o programa faz, critérios de aceite, resultados e limites |
| [Contexto técnico](docs/contexto/tecnico.md) | Fluxo, versões, variáveis de ambiente, números do PDF e testes |
| [ADRs](docs/adrs) | Por que cada decisão foi tomada |
| [Bibliotecas](docs/libs) | Comportamento das bibliotecas usadas |
| [Guidelines](docs/guidelines.md) | Padrões de código, bibliotecas e segredos |
| [Plano de ação](docs/plano-de-acao.md) e [tarefas](docs/tarefas.md) | Fases, riscos e passo a passo |
