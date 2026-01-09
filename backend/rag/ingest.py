from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import os

DB_PATH = "rag/vector_store"

EMBED_MODEL = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2"
)

def ingest_pdf(pdf_path):
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(docs)

    texts = [c.page_content for c in chunks]
    metadatas = [c.metadata for c in chunks]

    if os.path.exists(DB_PATH):
        db = FAISS.load_local(
            DB_PATH,
            EMBED_MODEL,
            allow_dangerous_deserialization=True
        )
        db.add_texts(texts, metadatas=metadatas)
    else:
        db = FAISS.from_texts(
            texts,
            EMBED_MODEL,
            metadatas=metadatas
        )

    db.save_local(DB_PATH)
