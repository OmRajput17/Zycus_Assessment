from rag.retriever import Retriever
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, LLM_MODEL
from prompts.ticket_prompt import TICKET_TRIAGE_PROMPT
from schemas import TriageOutput

class TriageAgent:
    """AI Agent for support ticket traige."""

    def __init__(self):
        self.retriever = Retriever()

        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model=LLM_MODEL,
            temperature=0
        )

        self.structured_llm = self.llm.with_structured_output(
            TriageOutput
        )

    def _build_context(self, documents):
        """Build context from retrieved KB documents."""

        context = []

        for document in documents:
            source = document.metadata.get("source", "Unknown")

            context.append(
                f"Source: {source}\n"
                f"Content:\n{document.page_content}"
            )

        return "\n\n---\n\n".join(context)

    def triage(self, subject:str, body:str) -> TriageOutput:
        "Analyze and classify a support ticket."

        query = f"{subject}\n{body}"

        documents = self.retriever.retrieve(query=query)

        context = self._build_context(documents=documents)

        prompt = TICKET_TRIAGE_PROMPT.format(
            subject = subject,
            body = body,
            context= context
        )

        response = self.structured_llm.invoke(prompt)

        return response