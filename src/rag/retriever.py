from config import TOP_K
from rag.vectorstore import VectorStoreManager


class Retriever:
    """Shared retriever used by all AI agents."""

    def __init__(self):
        self.vectorstore = VectorStoreManager().load()

    def retrieve(self, query: str, k: int = TOP_K, category: str | None = None):
        filter_dict = {"category":category.lower()} if category else None
        return self.vectorstore.similarity_search(
            query=query,
            k=k,
            filter = filter_dict
        )