import os
import sys
import time
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from search import describe_error, is_quota_error, open_store

ROOT = Path(__file__).resolve().parent.parent

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
EMBEDDING_BATCH = 20


def load_chunks(pdf_path: Path) -> list[Document]:
    pages = PyPDFLoader(str(pdf_path)).load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    chunks = splitter.split_documents(pages)
    for chunk in chunks:
        chunk.metadata = {key: value for key, value in chunk.metadata.items() if value not in ("", None)}
    return chunks


def embed_texts(embeddings: Embeddings, texts: list[str]) -> list[list[float]]:
    """Gera os vetores em lotes e espera um minuto quando a cota da API acaba.

    A camada gratuita do Gemini aceita 30 mil tokens por minuto, e o PDF do desafio passa
    um pouco disso. Com tudo em uma chamada só, a falha no fim perderia os vetores já prontos.
    """
    vectors = []
    for start in range(0, len(texts), EMBEDDING_BATCH):
        batch = texts[start : start + EMBEDDING_BATCH]
        try:
            vectors += embeddings.embed_documents(batch)
        except Exception as error:
            if not is_quota_error(error):
                raise
            print(
                f"Cota por minuto da API atingida em {start} de {len(texts)} chunks. Continuo em 60 segundos."
            )
            time.sleep(60)
            vectors += embeddings.embed_documents(batch)
    return vectors


def ingest_pdf() -> None:
    store = open_store()

    pdf_path = ROOT / os.environ["PDF_PATH"]
    if not pdf_path.is_file():
        raise RuntimeError(f"PDF não encontrado: {pdf_path}")

    chunks = load_chunks(pdf_path)
    if not chunks:
        raise RuntimeError(f"O PDF não tem texto para extrair: {pdf_path}")
    texts = [chunk.page_content for chunk in chunks]

    # Os vetores vêm antes de apagar a coleção: se a API falhar, a base atual continua de pé.
    try:
        vectors = embed_texts(store.embeddings, texts)
    except Exception as error:
        raise RuntimeError(
            f"Não foi possível gerar os embeddings, e o banco não foi alterado.\n{describe_error(error)}"
        ) from error

    store.delete_collection()
    store.create_collection()
    store.add_embeddings(
        texts=texts,
        embeddings=vectors,
        # A busca usa este campo para ignorar vetores de outro modelo.
        metadatas=[
            {**chunk.metadata, "embedding_model": os.environ["GOOGLE_EMBEDDING_MODEL"]} for chunk in chunks
        ],
    )

    print(f"{len(chunks)} chunks gravados na coleção {store.collection_name}.")


if __name__ == "__main__":
    try:
        ingest_pdf()
    except RuntimeError as error:
        sys.exit(f"Erro: {error}")
