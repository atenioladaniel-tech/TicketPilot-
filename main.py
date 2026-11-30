
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

# ==========================================
# 1. ENVIRONMENT AND GEMINI CONNECTION
# ==========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found. Check your .env file.")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"
MAX_TOOL_ROUNDS = 5

# ==========================================
# 2. SAMPLE ORDER DATABASE
# ==========================================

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

# ==========================================
# 3. TOOL ONE: ORDER LOOKUP
# ==========================================

def lookup_order_status(order_id: str):
    if order_id in orders:
        return orders[order_id]

    return {"error": "Order not found."}

# ==========================================
# 4. TOOL TWO: TICKET CLASSIFICATION
# ==========================================

def classify_ticket_category(text: str):
    text = text.lower()

    keywords = {
        "billing": [
            "payment", "charged", "charge", "billing",
            "money", "refund", "invoice", "price"
        ],
        "shipping": [
            "delivery", "shipping", "package",
            "tracking", "delivered", "dispatch"
        ],
        "bug": [
            "crash", "error", "bug", "login",
            "website", "application", "password"
        ]
    }

    for category, words in keywords.items():
        if any(word in text for word in words):
            return category

    return "other"

# ==========================================
# 5. TOOL THREE: REFUND ELIGIBILITY
# ==========================================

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

# ==========================================
# 6. GEMINI TOOL DECLARATIONS
# ==========================================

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
    "description": "Classify ticket text into billing, shipping, bug or other.",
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

tools = [
    {
        "function_declarations": [
            lookup_order_tool,
            classify_ticket_tool,
            refund_eligibility_tool
        ]
    }
]

# ==========================================
# 7. TOOL REGISTRY
# ==========================================

available_functions = {
    "lookup_order_status": lookup_order_status,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility
}

# ==========================================
# 8. AGENT SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are TicketPilot, a customer support triage agent.

Your job is to:
1. Read each customer support ticket carefully.
2. Identify the correct category: billing, shipping, bug, or other.
3. Use the available tools to gather relevant information before drafting a reply.
4. Use multiple tools when necessary.
5. Draft a short, polite and helpful response.
6. Include the suggested category in your final output.

TOOL RULES:
- Always use classify_ticket_category to identify the ticket category.
- Use lookup_order_status when an order ID is provided and order information is relevant.
- Use check_refund_eligibility when the customer explicitly requests a refund.
- Do not call tools that are unrelated to the customer's issue.

SAFETY AND ACCURACY RULES:
- Never invent order information, payment status, refund approval or delivery dates.
- Refund eligibility for review does not mean a refund has been approved or processed.
- Never promise a refund timeline unless the tool provides verified information.
- A duplicate payment complaint must be treated as a billing issue.
- Do not claim that an issue has been escalated unless an actual escalation tool has been called successfully.
- If information is insufficient, explain that further investigation is required.
- Never claim an action has been completed when it has not.

Keep replies concise, professional, empathetic and accurate.
"""

# ==========================================
# 9. MULTI-ROUND AGENT
# ==========================================

def process_ticket(ticket, simulate_safety_cap=False):

    print("\n" + "=" * 60)
    print("TICKET:", ticket["id"])
    print("SUBJECT:", ticket["subject"])

    ticket_text = (
        f"Subject: {ticket['subject']}\n"
        f"Message: {ticket['body']}\n"
        f"Customer email: {ticket['customer_email']}\n"
        f"Order ID: {ticket['order_id']}"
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

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        print(f"\n--- Tool round {round_number} ---")

        # Deterministic test of a repeatedly requested tool.
        if simulate_safety_cap:
            print("TEST: Confusing ticket keeps requesting another tool.")
            print("Simulated tool request: classify_ticket_category")
            tools_called.append("classify_ticket_category")
            continue

        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=conversation,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    tools=tools
                )
            )

        except Exception as error:
            print("GEMINI API ERROR:", error)
            final_reply = "Unable to process this ticket because of an API error."
            break

        function_calls = response.function_calls

        # No more tool calls: Gemini has finished.
        if not function_calls:
            final_reply = response.text or "No final reply was generated."
            break

        # Preserve Gemini's function-call response.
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

            function_responses.append(
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": result}
                )
            )

        # Send all tool results back to Gemini.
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

    print("\nSUGGESTED CATEGORY:", category)
    print("TOOLS CALLED:", tools_called)
    print("DRAFTED REPLY:", final_reply)

    return {
        "ticket_id": ticket["id"],
        "category": category,
        "tools_called": tools_called,
        "reply": final_reply
    }

# ==========================================
# 10. LOAD AND PROCESS ALL TICKETS
# ==========================================

with open("tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

print("\nTICKETPILOT - WEEK 2 MULTI-TOOL TRIAGE AGENT")
print("TOTAL SAMPLE TICKETS:", len(tickets))

results = []

for ticket in tickets:
    result = process_ticket(ticket)
    results.append(result)

# ==========================================
# 11. SAFETY CAP VERIFICATION
# ==========================================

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

# ==========================================
# 12. FINAL SUMMARY
# ==========================================

total_tool_calls = sum(
    len(result["tools_called"]) for result in results
)

print("\n" + "=" * 60)
print("TICKETPILOT PROCESSING COMPLETE")
print("=" * 60)

print("TICKETS PROCESSED:", len(results))
print("TOTAL TOOL CALLS:", total_tool_calls)
print("SAFETY CAP:", MAX_TOOL_ROUNDS)
print("SAFETY TEST:", safety_result["reply"])

print("\nALL TICKETS HAVE BEEN PROCESSED.")