# TicketPilot - AI Customer Support Triage Agent

TicketPilot is an AI-powered customer support triage agent built with Python and Google's Gemini API.

It automates customer support ticket classification, order status lookup, preliminary refund eligibility checks, and policy-grounded response generation using Retrieval-Augmented Generation (RAG).

For Week 4, TicketPilot was extended with a FastAPI backend, automated evaluation suite, request logging, input validation, error handling, and human-escalation guardrails.

Built by Ateniola Daniel Ekundayo as part of the SkillMe AI Engineer Virtual Internship.

---

## Project Overview

TicketPilot demonstrates how an AI agent can process customer support tickets, use multiple Python tools, retrieve relevant company policies, and generate reliable customer support replies.

The project evolves from a multi-tool AI agent into an API-based application with evaluation and safety mechanisms.

## Key Features

### 1. Multi-Tool AI Agent
- Automated ticket classification.
- Customer order status lookup.
- Preliminary refund eligibility checks.
- Multiple tool execution.
- AI-generated customer support replies.
- Maximum tool-call limit to prevent endless execution.

### 2. Retrieval-Augmented Generation (RAG)
- Loads five company policy documents.
- Generates document embeddings.
- Stores embeddings in a local cache.
- Retrieves relevant policy information using semantic similarity.
- Filters weak retrieval matches using a similarity threshold of 0.50.
- Includes policy source references in responses.
- Provides safe fallback responses when sufficient evidence is unavailable.

### 3. FastAPI Backend
TicketPilot exposes its AI agent through an HTTP API.

**Available endpoints:**

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome and status information |
| POST | `/triage` | Processes a customer support ticket |
| GET | `/docs` | Interactive API documentation |

The `/triage` endpoint accepts ticket information and returns:
- Ticket ID.
- Predicted category.
- Confidence estimate.
- Processing outcome.
- Customer support reply.
- Tools called.
- Retrieved policy sources.
- Escalation status and reasons.

### 4. Input Validation and Error Handling
- Rejects empty ticket subjects.
- Rejects empty ticket bodies.
- Uses Pydantic request validation.
- Handles processing failures with clear HTTP error responses.
- Prevents unhandled agent errors from crashing the API.

### 5. Human-Escalation Guardrails
TicketPilot includes safety checks that can escalate tickets to human support when:
- The category cannot be reliably determined.
- The classification tool was not successfully called.
- The estimated confidence is below the configured threshold.
- A policy-related ticket lacks policy retrieval.
- No supporting policy source is available.
- A customer reply cannot be generated.

The API returns an `escalate_to_human` outcome when these conditions are triggered.

Note: The current confidence value is a reliability estimate based on available agent output, not a calibrated Gemini probability.

### 6. Request Logging
Requests are recorded locally in `request_logs.jsonl`.

Each log entry includes:
- Ticket ID.
- Predicted category.
- Tools called.
- UTC timestamp.

This provides a basic record for reviewing agent activity.

### 7. Automated Evaluation
TicketPilot includes an evaluation dataset containing ten customer support test tickets.

The evaluator checks:
- Category prediction accuracy.
- Expected policy document retrieval.
- Overall evaluation performance.

**Latest evaluation results:**

| Metric | Result |
|---|---:|
| Category accuracy | 100% |
| Policy retrieval accuracy | 100% |
| Overall pass rate | 100% |
| Evaluation tickets passed | 10/10 |

An earlier failing classification case was investigated and corrected before the final evaluation.

---

## Available Agent Tools

### `classify_ticket_category()`
Classifies support tickets into:
- Billing
- Shipping
- Bug
- Other

### `lookup_order_status()`
Retrieves customer order information using an order ID.

### `check_refund_eligibility()`
Checks preliminary refund eligibility using available order information.

Refund eligibility does not mean a refund has been approved or processed.

### `search_policy_docs()`
Searches company policy documents and retrieves relevant information using semantic similarity.

---

## Policy Knowledge Base

The RAG system uses five policy documents:

- `refund_policy.txt`
- `return_policy.txt`
- `shipping_policy.txt`
- `cancellation_policy.txt`
- `escalation_policy.txt`

These documents provide the knowledge base used for policy-grounded responses.

## How the RAG Pipeline Works

1. Loads company policy documents.
2. Splits policy content into smaller chunks.
3. Generates document embeddings.
4. Stores embeddings in a local cache.
5. Converts customer questions into embeddings.
6. Compares question embeddings with policy embeddings.
7. Retrieves relevant policy information.
8. Filters weak retrieval matches.
9. Supplies relevant policy context to the AI agent.
10. Generates a response grounded in retrieved evidence.

---

## Project Structure

```text
TicketPilot/
│
├── main.py
├── api.py
├── policy_search.py
├── evaluate.py
├── eval_tickets.json
├── test_rag.py
├── tickets.json
├── embedding_cache.json
├── request_logs.jsonl
├── README.md
├── .gitignore
│
└── policy_docs/
    ├── refund_policy.txt
    ├── return_policy.txt
    ├── shipping_policy.txt
    ├── cancellation_policy.txt
    └── escalation_policy.txt
```

The `.env` file contains the private API key and must never be uploaded to GitHub.

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/atenioladaniel-tech/TicketPilot-
```

### 2. Navigate into the Project Folder

```bash
cd TicketPilot-
```

### 3. Install Dependencies

```bash
pip install google-genai python-dotenv fastapi uvicorn pydantic
```

### 4. Configure the Gemini API Key

Create a `.env` file in the project folder.

Add:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your actual API key.

### 5. Start the API Server

```bash
python -m uvicorn api:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

### 6. Open Interactive API Documentation

Visit:

`http://127.0.0.1:8000/docs`

Use the interactive documentation to test the `/triage` endpoint.

### 7. Run the Evaluation Suite

Open another terminal in the project folder and run:

```bash
python evaluate.py
```

The evaluation script processes the test dataset and prints category accuracy, policy retrieval accuracy, and overall pass rate.

### 8. Run RAG Tests

```bash
python test_rag.py
```

---

## Example API Request

**POST `/triage`**

```json
{
  "id": "W4-001",
  "subject": "I want a refund for my cancelled order",
  "body": "My order was cancelled but I have not received my refund. Please help.",
  "customer_email": "customer@example.com",
  "order_id": "A126"
}
```

The API returns a structured JSON response containing the ticket category, reply, tools used, policy sources, and escalation status.

---

## Testing and Verification

TicketPilot has been tested for:

- Multi-tool execution.
- Ticket classification.
- Order status lookup.
- Refund eligibility checks.
- Policy document retrieval.
- Policy-grounded responses.
- Empty request validation.
- API error handling.
- Request logging.
- Human-escalation behaviour.
- Evaluation against ten test tickets.

Latest evaluation result: **10/10 tests passed (100%).**

---

## Known Limitations

- The system depends on the availability and usage limits of the Gemini API.
- Evaluation results are based on a small set of ten fictional test tickets.
- Confidence estimates are heuristic and are not calibrated model probabilities.
- Policy documents contain sample company policies.
- Request logs are stored locally and are not connected to a production monitoring platform.
- Human escalation currently identifies tickets requiring manual review; it does not automatically notify a human support team.

TicketPilot is an educational prototype and is not yet a production-ready customer support platform.

---

## Technologies Used

- Python 3
- Google Gemini API
- Google GenAI SDK
- FastAPI
- Uvicorn
- Pydantic
- python-dotenv
- JSON
- Retrieval-Augmented Generation
- Semantic Search
- Embeddings

---

## Learning Outcomes

Through this project, I practised:

- Building multi-tool AI agents.
- Connecting LLMs to Python functions.
- Implementing multi-turn tool-calling workflows.
- Building a RAG pipeline.
- Generating and caching embeddings.
- Implementing semantic search.
- Grounding AI responses in retrieved documents.
- Building HTTP APIs with FastAPI.
- Validating API requests.
- Implementing safe failure mechanisms.
- Designing human-escalation guardrails.
- Creating automated evaluation datasets.
- Measuring agent accuracy.
- Logging API requests.
- Debugging and improving AI agent performance.

---

## Developer

**Ateniola Daniel Ekundayo**

Computer Science Student | Aspiring AI Engineer

Programme: SkillMe AI Engineer Virtual Internship

Project: TicketPilot - AI Customer Support Triage Agent

GitHub: https://github.com/atenioladaniel-tech/TicketPilot-