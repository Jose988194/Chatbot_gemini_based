import os
import chromadb
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

CHROMA_DIR="chromadb"
EMBEDDING_PROVIDER=os.getenv("EMBEDDING_PROVIDER")
GEMINI_EMBEDDING_MODEL=os.getenv("GEMINI_EMBEDDING_MODEL")
OLLAMA_EMBEDDING_MODEL=os.getenv("OLLAMA_EMBEDDING_MODEL")

_chroma_client= chromadb.PersistentClient(path=CHROMA_DIR)
_gemini_embeddings = None

def _get_gemini_embeddings():
    global _gemini_embeddings
    if _gemini_embeddings is None:
        _gemini_embeddings = GoogleGenerativeAIEmbeddings(model=GEMINI_EMBEDDING_MODEL)
    return _gemini_embeddings

def get_collection():
    collection_name = f"docs_{EMBEDDING_PROVIDER}"
    return _chroma_client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}
    )


def embed_texts(texts: list[str]) -> list[list[float]]:
    if EMBEDDING_PROVIDER == "ollama":
        import ollama
        response = ollama.embed(model=OLLAMA_EMBEDDING_MODEL, input=texts)
        return response["embeddings"]

    return _get_gemini_embeddings().embed_documents(texts)


def embed_query(query: str) -> list[float]:
    if EMBEDDING_PROVIDER == "ollama":
        import ollama
        response = ollama.embed(model=OLLAMA_EMBEDDING_MODEL, input=query)
        return response["embeddings"][0]

    return _get_gemini_embeddings().embed_query(query)


def retrieve_context(query: str, k: int = 4) -> str:
    collection = get_collection()
    if collection.count() == 0:
        return ""

    query_vector = embed_query(query)
    results = collection.query(
        query_embeddings=[query_vector],
        n_results=min(k, collection.count())
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    chunks = []
    for doc, meta in zip(documents, metadatas):
        source = meta.get("source", "documento")
        page = meta.get("page", "?")
        chunks.append(f"[Fuente: {source}, pág. {page}]\n{doc}")

    return "\n\n---\n\n".join(chunks)