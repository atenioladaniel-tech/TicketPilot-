import os
import json
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from policy_search import search_policy_docs


# ============================================================
# 1. ENVIRONMENT AND GEMINI CONNECTION
# ============================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found. Check your .env file.")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.1-flash-lite"
MAX_TOOL_ROUNDS = 5
MIN_POLICY_SCORE = 0.50


# ============================================================
# 2. SAMPLE ORDER DATABASE
# ============================================================

orders = {
    "A123": {
        "customer": "John",
        "status": "Shipped",
        "delivery_date": "November 30, 2026"
    },
    "A124": {
        "customer": "Mary",
        "status": "Delivered",
        "delivery_date": "November 25, 2026"
    },
    "A125": {
        "customer": "David",
        "status": "Processing",
        "delivery_date": "December 2, 2026"
    },
    "A126": {
        "customer": "Sarah",
        "status": "Cancelled",
        "delivery_date": "Not available"
    },
    "A127": {
        "customer": "Peter",
        "status": "In transit",
        "delivery_date": "November 29, 2026"
    }
}


# ============================================================
# 3. TOOL ONE: ORDER LOOKUP
# ============================================================

def lookup_order_status(order_id: str):
    if order_id in orders:
        return orders[order_id]

    return {"error": "Order not found."}


# ============================================================
# 4. TOOL TWO: TICKET CLASSIFICATION
# ============================================================

def classify_ticket_category(text: str):
    text = text.lower()

    account_access_terms = [
        "login",
        "log in",
        "log into",
        "sign in",
        "sign into",
        "password reset",
        "reset my password",
        "forgot password",
        "account access",
        "can't access my account",
        "cannot access my account",
        "unable to access my account",
        "cannot log in",
        "can't log in",
        "unable to log in"
    ]

    technical_failure_terms = [
        "crash",
        "crashes",
        "crashing",
        "software bug",
        "website error",
        "application error",
        "not loading",
        "fails to load",
        "failed to load",
        "broken",
        "technical issue",
        "website is down",
        "app is down",
        "checkout keeps failing",
        "checkout is broken"
    ]

    has_account_issue = any(
        phrase in text for phrase in account_access_terms
    )

    has_technical_failure = any(
        phrase in text for phrase in technical_failure_terms
    )

    if has_account_issue and not has_technical_failure:
        return "other"

    keywords = {
        "billing": [
            "payment", "charged", "charge", "billing",
            "money", "refund", "invoice", "price",
            "duplicate payment", "charged twice"
        ],

        "shipping": [
            "delivery", "shipping", "package",
            "tracking", "delivered", "dispatch"
        ],

        "bug": [
            "crash", "crashes", "crashing", "error",
            "bug", "not loading", "fails to load",
            "failed to load", "broken",
            "technical issue", "website is down",
            "app is down", "checkout keeps failing",
            "checkout is broken"
        ]
    }

    for category, words in keywords.items():
        if any(word in text for word in words):
            return category

    return "other"


# ============================================================
# 5. TOOL THREE: REFUND ELIGIBILITY
# ============================================================

def check_refund_eligibility(order_id: str):
    if order_id not in orders:
        return {
            "eligible": False,
            "reason": "Order not found. Manual review required."
        }

    status = orders[order_id]["status"]

    if status == "Cancelled":
        return {
            "eligible": True,
            "reason": "Order was cancelled. Eligible for refund review."
        }

    if status == "Delivered":
        return {
            "eligible": False,
            "reason": "Delivered order requires manual review."
        }

    return {
        "eligible": False,
        "reason": f"Order status is {status}. Further review required."
    }


# ============================================================
# 6. TOOL FOUR: POLICY DOCUMENT RETRIEVAL
# ============================================================

def retrieve_policy_context(query: str, top_k: int = 3):
    results = search_policy_docs(query, top_k=top_k)

    if not results:
        return {
            "found": False,
            "message": "No relevant policy information was retrieved."
        }

    relevant_results = [
        item for item in results
        if item.get("score", 0) >= MIN_POLICY_SCORE
    ]

    if not relevant_results:
        return {
            "found": False,
            "message": (
                "No sufficiently relevant policy information was found. "
                "The policy cannot be confirmed from available documents."
            )
        }

    return {
        "found": True,
        "results": relevant_results
    }


# ============================================================
# 7. GEMINI TOOL DECLARATIONS
# ============================================================

lookup_order_tool = {
    "name": "lookup_order_status",
    "description": "Look up a customer's order using their order ID.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "order_id": {
                "type": "STRING",
                "description": "Customer's order ID"
            }
        },
        "required": ["order_id"]
    }
}

classify_ticket_tool = {
    "name": "classify_ticket_category",
    "description": (
        "Classify ticket text into billing, shipping, bug or other. "
        "Account login and password-reset requests should normally be "
        "classified as other unless they describe a specific technical "
        "malfunction such as a crash or broken feature."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {
                "type": "STRING",
                "description": "Ticket subject and message"
            }
        },
        "required": ["text"]
    }
}

refund_eligibility_tool = {
    "name": "check_refund_eligibility",
    "description": "Check preliminary refund eligibility using an order ID.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "order_id": {
                "type": "STRING",
                "description": "Customer's order ID"
            }
        },
        "required": ["order_id"]
    }
}

search_policy_tool = {
    "name": "search_policy_docs",
    "description": (
        "Search company policy documents for verified rules "
        "about refunds, shipping, returns, cancellations and escalation. "
        "Call this before drafting replies involving policy rules."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "query": {
                "type": "STRING",
                "description": "The customer's policy question"
            },
            "top_k": {
                "type": "INTEGER",
                "description": "Number of policy chunks to retrieve"
            }
        },
        "required": ["query"]
    }
}


# ============================================================
# 8. AVAILABLE TOOLS
# ============================================================

tools = [
    {
        "function_declarations": [
            lookup_order_tool,
            classify_ticket_tool,
            refund_eligibility_tool,
            search_policy_tool
        ]
    }
]


# ============================================================
# 9. TOOL REGISTRY
# ============================================================

available_functions = {
    "lookup_order_status": lookup_order_status,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility,
    "search_policy_docs": retrieve_policy_context
}


# ============================================================
# 10. AGENT SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are TicketPilot, a customer support triage agent.

YOUR JOB:

1. Read each customer support ticket carefully.
2. Identify the correct ticket category.
3. Use available tools to gather relevant information.
4. Retrieve company policy documents before making policy-related claims.
5. Draft a short, polite and helpful customer response.
6. Include the suggested ticket category.

TOOL RULES:

- Always use classify_ticket_category.
- Use lookup_order_status when an order ID is provided and relevant.
- Use check_refund_eligibility when a customer requests a refund.
- Use search_policy_docs before drafting replies involving refunds,
  shipping, returns, cancellations, deadlines or company policies.
- Do not use unrelated tools.
- Use retrieved policy documents as the source of company policy rules.

CATEGORY CLASSIFICATION RULES:

- Classify payment, charge, invoice and refund complaints as billing.
- Classify delivery, shipping, package and tracking complaints as shipping.
- Classify website crashes, application crashes, broken features and
  actual software errors as bug.
- Classify general account access, login and password-reset requests
  as other when no specific technical malfunction is described.
- Do not classify a ticket as a bug only because it contains the words
  login, password, website or application.
- A website or application that crashes, fails to load or has a broken
  feature should be classified as bug.
- A customer who cannot sign in after resetting a password should
  normally be classified as other.

RAG AND POLICY RULES:

- Retrieve policy information before drafting policy-related replies.
- Never invent company policies.
- Only state policy rules supported by retrieved documents.
- Include the source filename when using retrieved policy information.
- If no sufficiently relevant policy information is found,
  clearly explain that the policy cannot currently be confirmed.
- Offer human support or further review when information is insufficient.
- Do not present an unrelated policy document as evidence.

SAFETY AND ACCURACY:

- Never invent order information, payment status or delivery dates.
- Refund eligibility for review does not mean a refund is approved.
- Never promise a refund timeline unless supported by policy documents.
- A duplicate payment complaint must be treated as a billing issue.
- Do not claim an issue has been escalated unless an actual
  escalation tool has been called successfully.
- Never claim an action has been completed when it has not.

Keep replies concise, professional, empathetic and accurate.
"""


# ============================================================
# 11. MULTI-ROUND AGENT
# ============================================================

def process_ticket(ticket, simulate_safety_cap=False):

    print("\n" + "=" * 60)
    print("TICKET:", ticket["id"])
    print("SUBJECT:", ticket["subject"])

    ticket_text = (
        f"Subject: {ticket['subject']}\n"
        f"Message: {ticket['body']}\n"
        f"Customer email: {ticket.get('customer_email', '')}\n"
        f"Order ID: {ticket.get('order_id', '')}"
    )

    conversation = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=ticket_text)]
        )
    ]

    tools_called = []
    category = "unknown"
    final_reply = None
    policy_sources = []

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        print(f"\n--- Tool round {round_number} ---")

        if simulate_safety_cap:
            print("TEST: Confusing ticket keeps requesting another tool.")
            print("Simulated tool request: classify_ticket_category")
            tools_called.append("classify_ticket_category")
            continue

        response = None

        for attempt in range(3):

            try:
                response = client.models.generate_content(
                    model=MODEL,
                    contents=conversation,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        tools=tools
                    )
                )

                break

            except Exception as error:

                error_text = str(error).lower()

                retryable = any(
                    code in error_text
                    for code in [
                        "503",
                        "500",
                        "502",
                        "504",
                        "429",
                        "resource_exhausted",
                        "rate limit",
                        "quota"
                    ]
                )

                if retryable and attempt < 2:

                    wait_time = 10 * (attempt + 1)

                    print(
                        f"Temporary Gemini API or quota error. "
                        f"Retrying in {wait_time} seconds..."
                    )

                    time.sleep(wait_time)

                else:

                    print("GEMINI API ERROR:", error)

                    final_reply = (
                        "Unable to process this ticket "
                        "because of a temporary API error. "
                        "Please try again later."
                    )

                    break

        if response is None:
            break

        function_calls = response.function_calls

        if not function_calls:

            final_reply = response.text or "No final reply was generated."

            break

        conversation.append(response.candidates[0].content)

        function_responses = []

        for function_call in function_calls:

            function_name = function_call.name
            arguments = dict(function_call.args)

            print("\nTOOL CALLED:", function_name)
            print("ARGUMENTS:", arguments)

            if function_name not in available_functions:

                result = {"error": "Unknown tool requested."}

            else:

                try:
                    result = available_functions[function_name](**arguments)

                except Exception as error:

                    result = {"error": str(error)}

            print("TOOL RESULT:", result)

            tools_called.append(function_name)

            if function_name == "classify_ticket_category":
                category = result

            if function_name == "search_policy_docs":

                if isinstance(result, dict) and result.get("found"):

                    for item in result.get("results", []):

                        source = item.get("source")

                        if source:
                            policy_sources.append(source)

            function_responses.append(
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": result}
                )
            )

        conversation.append(
            types.Content(
                role="user",
                parts=function_responses
            )
        )

    else:

        print("\nWARNING: Maximum tool-call rounds reached!")

        final_reply = (
            "Triage stopped because the maximum tool-call limit was reached."
        )

    policy_sources = sorted(set(policy_sources))

    if policy_sources and final_reply:

        final_reply += (
            "\n\nPolicy sources: "
            + ", ".join(policy_sources)
        )

    print("\nSUGGESTED CATEGORY:", category)
    print("TOOLS CALLED:", tools_called)
    print("POLICY SOURCES:", policy_sources)
    print("DRAFTED REPLY:", final_reply)

    return {
        "ticket_id": ticket["id"],
        "category": category,
        "tools_called": tools_called,
        "policy_sources": policy_sources,
        "reply": final_reply
    }


# ============================================================
# 12. LOAD AND PROCESS ALL TICKETS
# ============================================================

if __name__ == "__main__":

    with open("tickets.json", "r", encoding="utf-8") as file:
        tickets = json.load(file)

    print("\nTICKETPILOT - WEEK 4 AI SUPPORT AGENT")
    print("TOTAL SAMPLE TICKETS:", len(tickets))

    results = []

    for ticket in tickets:

        result = process_ticket(ticket)

        results.append(result)

    # ========================================================
    # 13. SAFETY CAP VERIFICATION
    # ========================================================

    print("\n" + "=" * 60)
    print("SAFETY CAP TEST")
    print("=" * 60)

    confusing_ticket = {
        "id": "T013",
        "subject": "Confusing test ticket",
        "body": (
            "This deliberately confusing test keeps requesting "
            "another tool and must not run forever."
        ),
        "customer_email": "test@example.com",
        "order_id": ""
    }

    safety_result = process_ticket(
        confusing_ticket,
        simulate_safety_cap=True
    )

    # ========================================================
    # 14. FINAL SUMMARY
    # ========================================================

    total_tool_calls = sum(
        len(result["tools_called"]) for result in results
    )

    total_policy_retrievals = sum(
        result["tools_called"].count("search_policy_docs")
        for result in results
    )

    print("\n" + "=" * 60)
    print("TICKETPILOT PROCESSING COMPLETE")
    print("=" * 60)

    print("TICKETS PROCESSED:", len(results))
    print("TOTAL TOOL CALLS:", total_tool_calls)
    print("POLICY RETRIEVAL CALLS:", total_policy_retrievals)
    print("SAFETY CAP:", MAX_TOOL_ROUNDS)
    print("SAFETY TEST:", safety_result["reply"])

    print("\nALL TICKETS HAVE BEEN PROCESSED.")