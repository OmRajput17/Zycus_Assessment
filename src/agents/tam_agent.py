import json
from datetime import datetime, timedelta

from langchain_groq import ChatGroq

from config import GROQ_API_KEY, LLM_MODEL, DATA_DIR

from prompts.tam_prompt import ACCOUNT_BRIEF_PROMPT
from schemas import AccountBrief

class TAMAgent:
    """Generates a TAM summary for a customer account."""

    def __init__(self):
        self.llm = ChatGroq(
            model=LLM_MODEL,
            groq_api_key=GROQ_API_KEY,
            temperature=0.0,
        )
        self.structured_llm = self.llm.with_structured_output(AccountBrief)

        self.accounts = self._load_json("accounts.json")
        self.tickets = self._load_json("tickets.json")

    def _load_json(self, filename:str):
        "Load the json file from the data directory."

        path = DATA_DIR / filename

        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    def _get_account(self, account_id):
        "Find an account by account ID."

        for account in self.accounts:
            if account["account_id"] == account_id:
                return account

        raise ValueError(f"Account not found: {account_id}")

    def _get_recent_tickets(self, account_id):
        cutoff = datetime.now().astimezone() - timedelta(days=90)

        tickets = [
            ticket
            for ticket in self.tickets
            if (
                ticket["account_id"] == account_id
                and datetime.fromisoformat(
                    ticket["created_at"].replace("Z", "+00:00")
                ) >= cutoff
            )
        ]

        # Deterministic ordering
        tickets.sort(key=lambda ticket: ticket["created_at"])

        return tickets
    
    def _build_ticket_context(self, tickets):
        if not tickets:
            return "No individual tickets from the last 90 days."

        context = []

        for ticket in tickets:
            context.append(
                f"""
                    [{ticket["ticket_id"]}] ({ticket["created_at"]})
                    Subject: {ticket["subject"]}
                    Status: {ticket["status"]}
                    Urgency: {ticket["urgency"]}
                    Product: {ticket["product"]}
                    Product Area: {ticket["product_area"]}

                    {ticket["body"]}
                """
            )

        return "\n---\n".join(context)

    def _validate_quotes(
            self,
            brief: AccountBrief,
            tickets: list[dict]
        ) -> AccountBrief:

        ticket_lookup = {
            ticket["ticket_id"]: (
                ticket["subject"] + " " + ticket["body"]
            )
            for ticket in tickets
        }

        verified_risks = []

        for risk in brief.flagged_risks:
            source_text = ticket_lookup.get(
                risk.source_ticket_id,
                ""
            )

            if risk.supporting_quote.strip() in source_text:
                verified_risks.append(risk)
            else:
                print(
                    f"WARNING: Unverified quote dropped for "
                    f"{risk.source_ticket_id}"
                )

        brief.flagged_risks = verified_risks

        return brief


    def summarize(self, account_id:str) -> AccountBrief:
        """Generate a TAM summary for an account."""

        account = self._get_account(account_id=account_id)

        tickets = self._get_recent_tickets(account_id=account_id)

        ticket_context = self._build_ticket_context(tickets=tickets)

        prompt = ACCOUNT_BRIEF_PROMPT.format(
            account = json.dumps(account, indent=2),
            tickets = ticket_context
        )

        response = self.structured_llm.invoke(prompt)

        return response
        