from typing import Literal, Optional
from pydantic import BaseModel, Field

class TriageOutput(BaseModel):
    product: str 
    product_area: str 
    category: str 
    urgency_tier: Literal["P1", "P2", "P3", "P4"]
    reasoning: str = Field(..., description="1-2 sentence justification for the classification")
    matched_kb_doc: Optional[str] = Field(None, description="folder/filename of matched KB doc, if any")
    recommended_team: str
    draft_first_response: str

class FlaggedRisk(BaseModel):
    risk_type: Literal["churn_signal", "escalation_signal"]
    description: str
    supporting_quote: str = Field(
        ...,
        description="Verbatim quote from the source ticket"
    )
    source_ticket_id: str


class AccountBrief(BaseModel):
    account_id: str
    executive_summary: str
    flagged_risks: list[FlaggedRisk]
    talking_points: list[str]
