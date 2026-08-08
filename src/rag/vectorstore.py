from langchain_chroma import Chroma 
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings


from config import (
    GROQ_API_KEY,
    EMBEDDING_MODEL,
    VECTOR_DB_DIR
)

class VectorStoreManager:
    """Handles creation and loading of the Chroma vector store."""

    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model = EMBEDDING_MODEL
        )

    def create(self, documents):
        vectorstore = Chroma.from_documents(
            documents= documents,
            embedding=self.embeddings,
            persist_directory=str(VECTOR_DB_DIR),
        )

        return vectorstore

    def load(self):
        return Chroma(
            persist_directory=str(VECTOR_DB_DIR),
            embedding_function=self.embeddings
        )