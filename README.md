
# TicketPilot - AI Customer Support Triage Agent

TicketPilot is a Python-based AI customer support triage agent powered by Google's Gemini API.

It processes customer support tickets, classifies issues, retrieves order information, checks preliminary refund eligibility, and uses Retrieval-Augmented Generation (RAG) to provide policy-grounded customer support replies.

Built as part of the SkillMe AI Engineer Virtual Internship.

## Project Overview

TicketPilot demonstrates the development of an AI agent that can use multiple Python tools, retrieve relevant company policy information, and generate helpful customer support replies.

The project includes:
- Multi-tool AI agent functionality.
- Automated ticket classification.
- Order status lookup.
- Preliminary refund eligibility checks.
- Retrieval-Augmented Generation (RAG).
- Policy-grounded responses.
- Safe fallback responses.
- Tool-call safety limits.

## Features

### Multi-Tool Agent
- Processes 12 sample customer support tickets.
- Classifies tickets into relevant categories.
- Retrieves customer order information.
- Checks preliminary refund eligibility.
- Executes multiple tool calls when necessary.
- Generates customer support reply drafts.

### Retrieval-Augmented Generation (RAG)
- Loads five company policy documents.
- Generates document embeddings.
- Stores embeddings in a local cache.
- Retrieves relevant policy information using similarity scores.
- Filters weak retrieval matches using a similarity threshold of 0.65.
- Provides policy source references.
- Prevents unsupported policy claims.

### Safety and Reliability
- Maximum of five tool-call rounds.
- Safety-cap verification.
- Retry handling for temporary Gemini API errors.
- Safe fallback when policy information cannot be confirmed.
- Escalation to human support when appropriate.

## Available Tools

### 1. lookup_order_status()
Retrieves customer order information using an order ID.

### 2. classify_ticket_category()
Classifies support tickets into:
- Billing
- Shipping
- Bug
- Other

### 3. check_refund_eligibility()
Checks preliminary refund eligibility based on order information.

Refund eligibility does not mean a refund has been approved or processed.

### 4. search_policy_docs()
Searches company policy documents and retrieves relevant information using semantic similarity.

## How RAG Works

1. Loads company policy documents.
2. Splits policy content into smaller chunks.
3. Generates embeddings for the document chunks.
4. Saves embeddings in a local cache.
5. Converts customer questions into embeddings.
6. Compares question embeddings with policy embeddings.
7. Retrieves the most relevant policy information.
8. Filters results using a similarity threshold.
9. Provides relevant policy context to the AI agent.
10. Generates a response grounded in the retrieved information.

If sufficient policy evidence is unavailable, TicketPilot provides a safe cannot-confirm response instead of inventing information.

## Policy Documents

The system uses five company policy documents:

- refund_policy.txt
- return_policy.txt
- shipping_policy.txt
- cancellation_policy.txt
- escalation_policy.txt

These documents provide the knowledge base used by the RAG retrieval system.

## Safety Mechanism

TicketPilot uses a maximum of five tool-call rounds per ticket.

This prevents endless tool-calling loops.

A safety-cap verification test simulates repeated tool requests and confirms that processing stops when the configured maximum is reached.

For policy-related questions, the agent must not invent company policies, promise unverified refunds, or make unsupported claims.

When sufficient evidence is unavailable, it directs the customer to human support.

## Technologies Used

- Python 3
- Google Gemini API
- Google GenAI SDK
- Google Embedding API
- python-dotenv
- JSON
- Retrieval-Augmented Generation
- Semantic Search

## Project Structure

TicketPilot/
├── main.py
├── policy_search.py
├── test_rag.py
├── test_gemini.py
├── tickets.json
├── embedding_cache.json
├── output.txt
├── README.md
├── .env
├── .gitignore
└── policy_docs/
    ├── refund_policy.txt
    ├── return_policy.txt
    ├── shipping_policy.txt
    ├── cancellation_policy.txt
    └── escalation_policy.txt

Note: .env contains the private API key and must not be uploaded to GitHub. The embedding cache is generated locally and can be rebuilt when necessary.

## Installation and Setup

### 1. Clone the Repository

git clone https://github.com/atenioladaniel-tech/TicketPilot-

### 2. Navigate into the Project Folder

cd TicketPilot-

### 3. Install Dependencies

pip install google-genai python-dotenv

### 4. Configure the API Key

Create a .env file in the project folder.

Add:

GEMINI_API_KEY=your_api_key_here

Never upload or share your actual API key.

### 5. Run TicketPilot

python main.py

### 6. Run the RAG Tests

python test_rag.py

The RAG tests check policy retrieval, similarity scores, and safe fallback responses for unsupported questions.

## Testing and Verification

TicketPilot was tested using 12 fictional customer support tickets.

Verification includes:

- Multi-tool execution.
- Policy document loading.
- Embedding generation and cache reuse.
- Refund policy retrieval.
- Unsupported policy question handling.
- Similarity-score filtering.
- Policy source retrieval.
- Safety-cap verification.

The safety-cap test confirms that the agent stops when the maximum of five tool-call rounds is reached.

## Learning Outcomes

Through this project, I practised:

- Building multi-tool AI agents.
- Connecting LLMs to Python functions.
- Implementing multi-turn tool-calling workflows.
- Building a basic RAG pipeline.
- Generating and caching embeddings.
- Implementing semantic search.
- Grounding AI responses in retrieved documents.
- Designing safe fallback responses.
- Testing AI agent behaviour.
- Handling temporary API errors.

## Developer

Built by Ateniola Daniel Ekundayo.

Programme: SkillMe AI Engineer Virtual Internship.

Project: TicketPilot - AI Customer Support Triage Agent.

Completed Modules: Week 2 - Multi-Tool Triage Agent; Week 3 - RAG for Policy-Grounded Replies.
