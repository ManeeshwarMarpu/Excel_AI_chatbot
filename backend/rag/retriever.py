from langchain_community.vectorstores import FAISS
from sentence_transformers import SentenceTransformer
from langchain_community.embeddings import HuggingFaceEmbeddings
import os

DB_PATH = "rag/vector_store"

EMBED_MODEL = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)

def retrieve_knowledge(query, k=5):
    if not os.path.exists(DB_PATH):
        return "", []

    db = FAISS.load_local(
        DB_PATH,
        EMBED_MODEL,
        allow_dangerous_deserialization=True
    )

    docs = db.similarity_search(query, k=k)

    text = "\n".join(d.page_content for d in docs)
    sources = [
        {
            "source": d.metadata.get("source", ""),
            "page": d.metadata.get("page", "")
        }
        for d in docs
    ]

    return text, sources
