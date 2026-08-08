from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agents.ticket_agent import TriageAgent
from agents.tam_agent import TAMAgent
from schemas import TriageOutput, AccountBrief


app = FastAPI(
    title="Zycus AI Support API",
    description="REST API for the Ticket Triage Agent and TAM Summary Agent.",
    version="0.1.0",
)

ticket_agent = TriageAgent()
tam_agent = TAMAgent()


# -------------------- Request models --------------------

class TriageRequest(BaseModel):
    subject: str
    body: str


class AccountSummaryRequest(BaseModel):
    account_id: str


# -------------------- Endpoints --------------------

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ticket/triage", response_model=TriageOutput)
def triage_ticket(request: TriageRequest):
    """Classify a support ticket using the Ticket Triage Agent."""
    try:
        return ticket_agent.triage(
            subject=request.subject,
            body=request.body,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.post("/account/summary", response_model=AccountBrief)
def account_summary(request: AccountSummaryRequest):
    """Generate a TAM summary for a customer account."""

    try:
        result = tam_agent.summarize(account_id=request.account_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return result
