
# TicketPilot – Multi-Tool Support Ticket Triage Agent

TicketPilot is a Python-based AI customer support triage agent built with Google's Gemini API.

It reads customer support tickets, identifies their categories, gathers relevant information using Python tools, and generates short, helpful customer replies.

## Project Overview

This project extends a single-tool AI agent into a multi-tool agent capable of making multiple tool calls before producing a final response.

## Features

- Processes 12 sample customer support tickets.
- Automatically classifies support tickets.
- Retrieves customer order information.
- Checks preliminary refund eligibility.
- Uses multiple tools when necessary.
- Generates customer support reply drafts.
- Includes a maximum tool-call limit to prevent endless loops.
- Uses a system prompt to guide agent behaviour and accuracy.

## Available Tools

### 1. lookup_order_status()
Retrieves order information using an order ID.

### 2. classify_ticket_category()
Classifies tickets into:
- Billing
- Shipping
- Bug
- Other

### 3. check_refund_eligibility()
Checks preliminary refund eligibility based on the order status.

Refund eligibility does not mean a refund has been approved or processed.

## How the Agent Works

1. Loads customer support tickets from `tickets.json`.
2. Sends each ticket to Gemini.
3. Gemini analyses the ticket and requests relevant tools.
4. Python executes the requested tools.
5. Tool results are returned to Gemini.
6. Gemini can request additional tools when necessary.
7. The agent continues until Gemini produces a final response or the safety limit is reached.
8. The program prints the suggested category, tools called, and drafted reply.

## Safety Mechanism

TicketPilot uses a maximum of five tool-call rounds per ticket.

This prevents the agent from continuing indefinitely when repeated tool calls occur.

A safety-cap verification test simulates repeated tool requests to demonstrate that the loop stops at the configured limit.

## Technologies Used

- Python 3
- Google Gemini API
- Google GenAI SDK
- python-dotenv
- JSON

## Project Structure

```text
TicketPilot/
│
├── main.py
├── tickets.json
├── README.md
├── .env
└── .gitignore
```

## Installation and Setup

1. Clone the repository.

```bash
git clone https://github.com/atenioladaniel-tech/TicketPilot-
```

2. Navigate into the project folder.

3. Install the dependencies.

```bash
pip install google-genai python-dotenv
```

4. Create a `.env` file and add your Gemini API key.

```env
GEMINI_API_KEY=your_api_key_here
```

Never share or upload your API key.

5. Run the agent.

```bash
python main.py
```

## Testing

The sample dataset contains 12 fictional support tickets.

The program reports:
- Number of tickets processed.
- Total tool calls.
- Suggested category for each ticket.
- Tools called for each ticket.
- Drafted customer replies.
- Safety-cap test result.

## Learning Outcomes

Through this project, I practised:

- Building multi-tool AI agents.
- Connecting an LLM to Python functions.
- Implementing multi-turn tool-calling loops.
- Designing system prompts and tool descriptions.
- Handling tool responses.
- Implementing basic agent safety limits.
- Testing and improving AI agent behaviour.

## Developer

Built by **Ateniola Daniel Ekundayo** as part of the SkillMe AI Engineer Virtual Internship – Week 2.

**Project:** TicketPilot – Multi-Tool Support Ticket Triage Agent.



## Week 3: RAG for Policy-Grounded Replies

### Overview
TicketPilot now uses Retrieval-Augmented Generation (RAG) to provide customer support replies grounded in company policy documents.

### Features Implemented
- Created five policy documents covering refunds, shipping, returns, cancellations and escalations.
- Loaded and processed policy documents for retrieval.
- Generated and cached document embeddings.
- Implemented policy search using similarity scores.
- Added a similarity threshold of 0.65 to filter weak matches.
- Integrated policy retrieval into the TicketPilot agent's tool-calling workflow.
- Added safe fallback responses when policy information cannot be confirmed.
- Added policy source citations to drafted replies.
- Reused cached embeddings to avoid unnecessary regeneration.

### Testing
- Tested retrieval for refund-related questions.
- Tested retrieval for unsupported questions about customer support working hours.
- Confirmed that unsupported policy questions receive a safe fallback response.
- Verified embedding cache reuse.
- Tested policy relevance using similarity scores.

### Safety
TicketPilot must not invent company policies, promise unverified refunds or delivery dates, or confirm exceptions without appropriate support review.

When sufficient policy evidence is unavailable, the agent should state that it cannot confirm the information and direct the customer to human support.

### Project Structure
- `main.py` - Main TicketPilot agent.
- `policy_search.py` - Policy retrieval and embedding cache.
- `policy_docs/` - Company policy documents.
- `embedding_cache.json` - Cached document embeddings.
- `test_rag.py` - Local RAG testing.
