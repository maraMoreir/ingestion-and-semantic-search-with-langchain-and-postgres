import os

from dotenv import load_dotenv
from google import genai
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import Runnable, chain
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector

load_dotenv()

REQUIRED_ENV = (
    "GOOGLE_API_KEY",
    "GOOGLE_EMBEDDING_MODEL",
    "GOOGLE_LLM_MODEL",
    "DATABASE_URL",
    "PG_VECTOR_COLLECTION_NAME",
    "PDF_PATH",
)

TOP_K = 10
API_TIMEOUT_SECONDS = 30

PROMPT_TEMPLATE = """
CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""


def open_store() -> PGVector:
    """Abre a coleção no banco.

    A ingestão e a busca usam esta mesma função porque vetores de modelos
    diferentes não são comparáveis: as duas precisam do mesmo modelo e coleção.
    """
    missing = [name for name in REQUIRED_ENV if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            f"Faltam variáveis no arquivo .env: {', '.join(missing)}. Use o .env.example como modelo."
        )

    embeddings = GoogleGenerativeAIEmbeddings(model=os.environ["GOOGLE_EMBEDDING_MODEL"])
    # O LangChain não repassa tempo limite para os embeddings. Sem este cliente, uma queda
    # de rede deixa o terminal parado por minutos.
    embeddings.client = genai.Client(
        api_key=os.environ["GOOGLE_API_KEY"],
        http_options={"timeout": API_TIMEOUT_SECONDS * 1000},
    )
    try:
        return PGVector(
            embeddings=embeddings,
            collection_name=os.environ["PG_VECTOR_COLLECTION_NAME"],
            connection=os.environ["DATABASE_URL"],
        )
    except Exception as error:
        raise RuntimeError(
            f"Não foi possível abrir o banco. Ele está no ar? (docker compose up -d)\n{describe_error(error)}"
        ) from error


def is_quota_error(error: Exception) -> bool:
    return "RESOURCE_EXHAUSTED" in str(error)


def describe_error(error: Exception) -> str:
    """Resume uma falha para o terminal, sem o JSON que a API do Gemini manda junto."""
    if is_quota_error(error):
        return "A cota da API do Gemini acabou. Tente de novo em um minuto; se continuar, foi a cota do dia."
    if "API_KEY_INVALID" in str(error):
        return "A GOOGLE_API_KEY do arquivo .env não é válida."
    return str(error).partition("\n")[0]


def search_prompt() -> Runnable[str, str] | None:
    """Monta a chain que recebe uma pergunta e devolve a resposta em texto."""
    try:
        store = open_store()
    except RuntimeError as error:
        print(error)
        return None

    @chain
    def retrieve(question: str) -> dict[str, str]:
        # O filtro evita comparar com vetores de outro modelo, que dariam respostas erradas sem avisar.
        results = store.similarity_search_with_score(
            question, k=TOP_K, filter={"embedding_model": os.environ["GOOGLE_EMBEDDING_MODEL"]}
        )
        if not results:
            raise RuntimeError(
                "O banco não tem trechos gerados com o modelo de embedding atual. Rode: python src/ingest.py"
            )
        context = "\n\n".join(doc.page_content for doc, _score in results)
        return {"contexto": context, "pergunta": question}

    prompt = PromptTemplate.from_template(PROMPT_TEMPLATE)
    # Com o padrão de 6 tentativas, o chat fica mais de 30 segundos parado quando a cota acaba.
    llm = ChatGoogleGenerativeAI(
        model=os.environ["GOOGLE_LLM_MODEL"], timeout=API_TIMEOUT_SECONDS, max_retries=3
    )
    return retrieve | prompt | llm | StrOutputParser()
