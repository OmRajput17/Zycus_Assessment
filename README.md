# Zycus AI Engineer Assessment

## Overview

This project implements two AI agents for an enterprise SaaS support platform:

**Ticket Triage Agent** — Analyzes incoming customer support tickets, classifies them by product, product area, category, and urgency, retrieves relevant knowledge-base documentation, and generates a structured triage output including a recommended support team and a draft first response.

**TAM Summary Agent** — Generates a Technical Account Manager briefing for a customer account by combining account-level metadata with recent support ticket history. The agent identifies churn and escalation risks, provides an executive summary and talking points, and grounds every flagged risk with a verbatim supporting quote and source ticket ID.

## Architecture

### Ticket Triage Agent

```
Support Ticket (subject + body)
  → Semantic search against knowledge-base vector store (Chroma)
  → Retrieved KB context + ticket content → Groq LLM (Llama 3.3 70B)
  → Pydantic structured output (TriageOutput)
```

### TAM Summary Agent

```
Account ID
  → Load account metadata + filter tickets to last 90 days
  → Account context + ticket context → Groq LLM (Llama 3.3 70B)
  → Pydantic structured output (AccountBrief)
  → Programmatic quote validation against source tickets
```

## Project Structure

```
Zycus_Assessment/
├── data/
│   ├── tickets.json                        # Synthetic support tickets
│   └── accounts.json                       # Synthetic customer accounts
├── knowledge-base/
│   ├── products/
│   │   ├── analyticshub.md
│   │   ├── cloudsync.md
│   │   ├── databridge-pro.md
│   │   ├── securevault.md
│   │   └── workflowengine.md
│   ├── troubleshooting/
│   │   ├── authentication-sso.md
│   │   └── performance-and-integrations.md
│   ├── billing/
│   │   └── billing-and-plans.md
│   └── onboarding/
│       └── onboarding-guide.md
├── src/
│   ├── agents/
│   │   ├── ticket_agent.py                 # Ticket Triage Agent
│   │   └── tam_agent.py                    # TAM Summary Agent
│   ├── prompts/
│   │   ├── ticket_prompt.py                # Ticket triage prompt template
│   │   └── tam_prompt.py                   # TAM summary prompt template
│   ├── rag/
│   │   ├── ingest.py                       # Knowledge-base ingestion pipeline
│   │   ├── retriever.py                    # Semantic retrieval interface
│   │   └── vectorstore.py                  # Chroma vector store manager
│   ├── app.py                              # FastAPI REST API
│   ├── config.py                           # Configuration and environment variables
│   └── schemas.py                          # Pydantic output schemas
├── main.py                                 # Agent runner
├── evaluate.py                             # Evaluation script
├── ui.py                                   # Streamlit frontend dashboard
├── DESIGN.md                               # Design considerations
├── DATA_SCHEMA.md                          # Dataset schema reference
├── pyproject.toml                          # Project dependencies (uv)
└── requirements.txt                        # Pip-compatible dependency list
```

## Features

### Ticket Triage Agent

- Product classification (DataBridge Pro, WorkflowEngine, AnalyticsHub, etc.)
- Product area classification
- Issue category classification (Bug, Feature Request, How-To, Performance, Billing, Integration, Onboarding, Data Loss)
- Urgency tier classification (P1–P4)
- Knowledge-base document retrieval and matching via semantic search
- Recommended support team assignment
- Draft first response generation
- Pydantic structured output enforcement (`TriageOutput`)

### TAM Summary Agent

- Account-level analysis using health status, ARR, usage trend, renewal date, and escalation notes
- Recent support ticket filtering (last 90 days)
- Executive summary generation
- Churn and escalation risk detection (`churn_signal`, `escalation_signal`)
- Source ticket ID attribution for each flagged risk
- Verbatim supporting quote from source tickets
- Programmatic quote validation — risks with unverifiable quotes are dropped
- Pydantic structured output enforcement (`AccountBrief`)

### User Interface

- A clean, professional SaaS-style Streamlit dashboard for interacting with both agents
- "Ticket Triage" interface for testing the support routing workflow
- "TAM Account Summary" interface for generating and analyzing account health briefs

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Runtime |
| Groq (Llama 3.3 70B) | LLM inference |
| LangChain | LLM orchestration and structured output |
| LangChain-Groq | Groq LLM integration |
| Chroma | Vector store for knowledge-base retrieval |
| HuggingFace Embeddings | Sentence embeddings (`all-MiniLM-L6-v2`) |
| Pydantic | Structured output schema validation |
| python-dotenv | Environment variable management |
| Streamlit | Web application framework for the frontend UI |

## Setup

### 1. Install dependencies

The assessment expects a clean Python installation using pip:

```bash
pip install -r requirements.txt
```

Alternatively, the project fully supports [uv](https://docs.astral.sh/uv/) for dependency management:

```bash
uv sync
```

### 2. Configure environment variables

Create a `.env` file in the project root with the required API key:

```
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Ingest the knowledge base

Build the vector store from the knowledge-base documents before running the agents:

```bash
python -m src.rag.ingest
```

This loads the Markdown files from `knowledge-base/`, splits them into chunks, generates embeddings, and persists the Chroma vector store to the `vectorstore/` directory.

## Running the Project

All commands are run from the project root. The `src/` directory is the Python source root.

**Run the Ticket Triage Agent or TAM Summary Agent:**

```bash
python main.py
```

`main.py` currently runs the TAM Agent for a specific account. To run the Ticket Agent, uncomment the ticket-agent section and comment out the TAM-agent section in `main.py`.

**Run the API server:**

```bash
uv run uvicorn src.app:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive documentation is served at `/docs`.

**Run the Streamlit frontend dashboard:**

In a separate terminal, run:

```bash
uv run streamlit run ui.py
```

This will launch the web interface, usually at `http://localhost:8501`.

### API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/ticket/triage` | Classify a support ticket |
| `POST` | `/account/summary` | Generate a TAM account briefing |

**POST /ticket/triage** — Request body:

```json
{
  "subject": "Unable to connect DataBridge Pro to Connectors",
  "body": "Our Connectors pipeline has been failing..."
}
```

**POST /account/summary** — Request body:

```json
{
  "account_id": "ACC-3336"
}
```

Returns `404` if the account ID does not exist.

**Run evaluation:**

```bash
python evaluate.py
```

This evaluates both agents and prints metrics to the console.

## Evaluation

### Ticket Agent

| Metric | Score |
|---|---|
| Product accuracy | 100% |
| Product Area accuracy | 50% |
| Category accuracy | 0% |
| Urgency accuracy | 33.3% |

Evaluation uses exact-match comparison against labelled fields from the supplied synthetic ticket dataset. Some synthetic labels differ semantically from the natural-language content of the corresponding tickets (e.g., a ticket describing an integration failure may carry a "Billing" label). As a result, exact-match evaluation does not always represent semantic correctness of the agent's classification.

### TAM Agent

| Metric | Score |
|---|---|
| Schema validity | 100% |
| Ticket ID validity | 100% |
| Quote grounding | 100% |

The TAM evaluation validates that the structured output conforms to the Pydantic schema, that all referenced ticket IDs belong to the target account, and that every supporting quote appears verbatim in its source ticket. The evaluation includes an account with no recent ticket history to verify the agent does not fabricate ticket-level evidence.

## Design Considerations

- **Knowledge-base retrieval** — Ticket classification is grounded in product documentation via RAG to improve accuracy and reduce hallucination.
- **Pydantic structured output** — Both agents use LangChain's `with_structured_output` to enforce schema-valid responses directly from the LLM.
- **TAM evidence validation** — Every flagged risk is programmatically verified against the source ticket text. Unverifiable quotes are dropped.
- **Ticket context filtering** — The TAM Agent limits ticket context to the last 90 days to keep prompts focused and reduce token usage.
- **Hallucination mitigation** — Prompts explicitly instruct the LLM not to invent KB documents, ticket IDs, or supporting quotes.
- **PII and security** — API keys are loaded from environment variables. In production, PII masking and role-based access controls would be applied before sending data to an external LLM.
- **Scaling** — The system can be extended with response caching, async ticket processing, rate limiting, and additional retrieval optimizations.

Detailed design rationale is documented in [DESIGN.md](DESIGN.md).

## Limitations

- **Category and urgency classification accuracy** — Exact-match accuracy for these fields is low. This is partly attributable to ambiguous or inconsistent labels in the synthetic dataset, but also reflects the difficulty of fine-grained classification without an explicit taxonomy provided to the model.
- **Single LLM provider** — The system depends on Groq API availability. There is no fallback provider or retry logic.
- **Static knowledge base** — The knowledge base is ingested once and does not update dynamically. New product documentation requires re-ingestion.
- **Evaluation coverage** — Evaluation uses a small subset of the available data. Results may not generalise to the full dataset.

## Future Improvements

- **Broader evaluation coverage** — Expand the evaluation dataset and introduce semantic similarity metrics alongside exact match.
- **Response caching** — Cache LLM responses for repeated queries to reduce latency and API cost.
- **Classification consistency** — Provide an explicit classification taxonomy in the prompt and use few-shot examples to improve category and urgency accuracy.
- **Retry and fallback logic** — Add exponential backoff and optional fallback LLM providers for production resilience.
