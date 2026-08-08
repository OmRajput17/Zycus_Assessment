from pathlib import Path
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import (
    KB_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

from rag.vectorstore import VectorStoreManager


class KnowledgeBaseIngestor:
    """Loads the knowledge base and creates the vector database."""

    def __init__(self):
        self.loader = DirectoryLoader(
            str(KB_DIR),
            glob="**/*.md",
            loader_cls=TextLoader
        )

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size = CHUNK_SIZE,
            chunk_overlap = CHUNK_OVERLAP
        )

        self.vectorstore = VectorStoreManager()

    def load_documents(self):
        documents = self.loader.load()
        
        for doc in documents:
            source_path = Path(doc.metadata["source"])
            doc.metadata["category"] = source_path.parent.name
            doc.metadata["filename"] = source_path.name

        print(f"Loaded {len(documents)} documents.")
        return documents

    def split_documents(self, documents):
        chunks = self.splitter.split_documents(documents=documents)
        print(f"Created {len(chunks)} chunks")
        return chunks

    def ingest(self):
        documents = self.load_documents()
        chunks = self.split_documents(documents)

        self.vectorstore.create(chunks)

        print("Vector Database created successfully.")

if __name__ == "__main__":
    ingestor = KnowledgeBaseIngestor()
    ingestor.ingest()