# import json
# from agents.ticket_agent import TriageAgent


# agent = TriageAgent()

# with open("data/tickets.json", "r", encoding="utf-8") as f:
#     tickets = json.load(f)

# for ticket in tickets[:5]:
#     result = agent.triage(
#         subject=ticket["subject"],
#         body=ticket["body"],
#     )

#     print("\n" + "=" * 80)
#     print(f"Ticket ID: {ticket['ticket_id']}")

#     print("\nPredicted:")
#     print(result.model_dump_json(indent=2))

#     print("\nActual:")
#     print({
#         "product": ticket["product"],
#         "product_area": ticket["product_area"],
#         "category": ticket["category"],
#         "urgency_tier": ticket["urgency"],
#     })

from agents.tam_agent import TAMAgent


agent = TAMAgent()

result = agent.summarize("ACC-3033")

print(f"Account ID: {result.account_id}")
print("\n" + "=" * 80)
print("\nTAM Summary:")
print(result.model_dump_json(indent=2))

