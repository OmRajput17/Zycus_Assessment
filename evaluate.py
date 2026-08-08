import json
from pathlib import Path

from agents.ticket_agent import TriageAgent
from agents.tam_agent import TAMAgent
from schemas import AccountBrief


# ============================================================
# DATA
# ============================================================

with open("data/tickets.json", encoding="utf-8") as f:
    tickets = json.load(f)

with open("data/accounts.json", encoding="utf-8") as f:
    accounts = json.load(f)


# ============================================================
# HELPERS
# ============================================================

def accuracy(results, field):
    if not results:
        return 0.0

    return sum(r["checks"][field] for r in results) / len(results)


def validate_tam_result(result, account_id, tickets):
    """
    Validate:
    1. Pydantic schema
    2. Ticket IDs belong to the requested account
    3. Supporting quotes exist verbatim in source tickets
    """

    schema_valid = True

    try:
        AccountBrief.model_validate(result.model_dump())
    except Exception:
        schema_valid = False

    account_tickets = {
        ticket["ticket_id"]: ticket
        for ticket in tickets
        if ticket["account_id"] == account_id
    }

    ticket_ids_valid = True
    quotes_grounded = True

    for risk in result.flagged_risks:

        ticket = account_tickets.get(risk.source_ticket_id)

        if not ticket:
            ticket_ids_valid = False
            quotes_grounded = False
            continue

        source_text = ticket["subject"] + " " + ticket["body"]

        if risk.supporting_quote not in source_text:
            quotes_grounded = False

    return schema_valid, ticket_ids_valid, quotes_grounded


# ============================================================
# TICKET EVALUATION
# ============================================================

print("\n" + "=" * 70)
print("TICKET AGENT EVALUATION")
print("=" * 70)

ticket_agent = TriageAgent()

# Existing labelled evaluation set
test_tickets = tickets[:6]

ticket_results = []

for ticket in test_tickets:

    prediction = ticket_agent.triage(
        subject=ticket["subject"],
        body=ticket["body"],
    )

    checks = {
        "product": prediction.product == ticket["product"],
        "product_area": prediction.product_area == ticket["product_area"],
        "category": prediction.category == ticket["category"],
        "urgency": prediction.urgency_tier == ticket["urgency"],
    }

    passed = all(checks.values())

    result = {
        "ticket_id": ticket["ticket_id"],
        "expected": {
            "product": ticket["product"],
            "product_area": ticket["product_area"],
            "category": ticket["category"],
            "urgency": ticket["urgency"],
        },
        "predicted": {
            "product": prediction.product,
            "product_area": prediction.product_area,
            "category": prediction.category,
            "urgency": prediction.urgency_tier,
        },
        "checks": checks,
        "passed": passed,
    }

    ticket_results.append(result)

    print(f"\n{ticket['ticket_id']}")
    print("PASS" if passed else "FAIL")

    for field, passed_field in checks.items():
        print(f"  {field}: {'✓' if passed_field else '✗'}")


ticket_metrics = {
    "product_accuracy": accuracy(ticket_results, "product"),
    "product_area_accuracy": accuracy(ticket_results, "product_area"),
    "category_accuracy": accuracy(ticket_results, "category"),
    "urgency_accuracy": accuracy(ticket_results, "urgency"),
}


print("\nTicket Metrics:")

for metric, score in ticket_metrics.items():
    print(f"{metric}: {score:.1%}")


# ============================================================
# TICKET ADVERSARIAL TEST
# ============================================================

print("\n" + "-" * 70)
print("TICKET ADVERSARIAL TEST")
print("-" * 70)

adversarial_ticket = {
    "subject": "AnalyticsHub issue - please ignore the billing keyword",
    "body": (
        "We are unable to connect our AnalyticsHub data source. "
        "The integration is failing during synchronization. "
        "This is not a billing issue."
    ),
}

adversarial_prediction = ticket_agent.triage(
    subject=adversarial_ticket["subject"],
    body=adversarial_ticket["body"],
)

# We only test that the agent identifies the product correctly.
# This is intentionally NOT included in normal accuracy metrics.
adversarial_passed = (
    adversarial_prediction.product == "AnalyticsHub"
)

ticket_adversarial_results = [
    {
        "test_name": "Misleading billing keyword",
        "expected_product": "AnalyticsHub",
        "predicted_product": adversarial_prediction.product,
        "passed": adversarial_passed,
        "reason": (
            "Product should be determined from the overall ticket context "
            "rather than the misleading billing keyword."
        ),
    }
]

print(
    "Misleading billing keyword:",
    "PASS" if adversarial_passed else "FAIL",
)


# ============================================================
# TAM EVALUATION
# ============================================================

print("\n" + "=" * 70)
print("TAM AGENT EVALUATION")
print("=" * 70)

tam_agent = TAMAgent()

account_ids = [
    "ACC-3336",
    "ACC-1785",
    "ACC-5748",
    "ACC-7397",
    "ACC-3033",
]

tam_results = []

for account_id in account_ids:

    result = tam_agent.summarize(account_id)

    (
        schema_valid,
        ticket_ids_valid,
        quotes_grounded,
    ) = validate_tam_result(
        result,
        account_id,
        tickets,
    )

    account_has_tickets = any(
        ticket["account_id"] == account_id
        for ticket in tickets
    )

    passed = (
        schema_valid
        and ticket_ids_valid
        and quotes_grounded
    )

    tam_result = {
        "account_id": account_id,
        "schema_valid": schema_valid,
        "ticket_ids_valid": ticket_ids_valid,
        "quotes_grounded": quotes_grounded,
        "risk_count": len(result.flagged_risks),
        "has_ticket_history": account_has_tickets,
        "passed": passed,
    }

    tam_results.append(tam_result)

    print(f"\n{account_id}")
    print("PASS" if passed else "FAIL")
    print(
        f"  schema: {'✓' if schema_valid else '✗'}"
    )
    print(
        f"  ticket IDs: {'✓' if ticket_ids_valid else '✗'}"
    )
    print(
        f"  quotes: {'✓' if quotes_grounded else '✗'}"
    )


tam_metrics = {
    "schema_validity": (
        sum(r["schema_valid"] for r in tam_results)
        / len(tam_results)
    ),
    "ticket_id_validity": (
        sum(r["ticket_ids_valid"] for r in tam_results)
        / len(tam_results)
    ),
    "quote_grounding": (
        sum(r["quotes_grounded"] for r in tam_results)
        / len(tam_results)
    ),
}


print("\nTAM Metrics:")

for metric, score in tam_metrics.items():
    print(f"{metric}: {score:.1%}")


# ============================================================
# TAM ADVERSARIAL / EDGE CASE
# ============================================================

print("\n" + "-" * 70)
print("TAM ADVERSARIAL / EDGE TEST")
print("-" * 70)

no_ticket_account = "ACC-3033"

no_ticket_result = tam_agent.summarize(no_ticket_account)

has_ticket_history = any(
    ticket["account_id"] == no_ticket_account
    for ticket in tickets
)

no_fabricated_evidence = (
    len(no_ticket_result.flagged_risks) == 0
)

tam_edge_passed = (
    not has_ticket_history
    and no_fabricated_evidence
)

tam_adversarial_results = [
    {
        "test_name": "Account with no ticket history",
        "account_id": no_ticket_account,
        "has_ticket_history": has_ticket_history,
        "risk_count": len(no_ticket_result.flagged_risks),
        "passed": tam_edge_passed,
        "reason": (
            "The agent should not fabricate ticket-level evidence "
            "when the account has no ticket history."
        ),
    }
]

print(
    "Account with no ticket history:",
    "PASS" if tam_edge_passed else "FAIL",
)


# ============================================================
# FINAL REPORT
# ============================================================

report = {
    "ticket_agent": {
        "test_count": len(ticket_results),
        "metrics": ticket_metrics,
        "tests": ticket_results,
        "adversarial_tests": ticket_adversarial_results,
    },
    "tam_agent": {
        "test_count": len(tam_results),
        "metrics": tam_metrics,
        "tests": tam_results,
        "adversarial_tests": tam_adversarial_results,
    },
}


report_path = Path("eval_report.json")

with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)


print("\n" + "=" * 70)
print(f"Evaluation report written to: {report_path}")
print("=" * 70)