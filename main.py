import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)
# TICKETPILOT - Support Ticket Triage Agent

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

def lookup_order_status(order_id):
    if order_id in orders:
        return orders[order_id]

    return "Order not found."
lookup_order_tool = {
    "name": "lookup_order_status",
    "description": "Look up an order using its order ID.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "order_id": {
                "type": "STRING",
                "description": "The customer's order ID"
            }
        },
        "required": ["order_id"]
    }
}
tools = [
    {
        "function_declarations": [
            lookup_order_tool
        ]
    }
]


print(lookup_order_status("A123"))
print(lookup_order_status("Z999"))
instructions = """
You are TicketPilot, a customer support assistant.
Answer only what the customer asks.
Be brief, friendly and accurate.
Use the order lookup tool when order information is needed.
Never invent order details.
"""

customer_question = input("How can I help you today? ")

print("\nCustomer:", customer_question)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"{instructions}\nCustomer: {customer_question}",
    config=types.GenerateContentConfig(tools=tools)
)

if response.function_calls:
    function_call = response.function_calls[0]

    print("\nTool requested:", function_call.name)
    print("Arguments:", function_call.args)

    if function_call.name == "lookup_order_status":
        result = lookup_order_status(**function_call.args)

        print("\nPython function result:", result)

        function_response = types.Part.from_function_response(
            name=function_call.name,
            response={"result": result}
        )

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=customer_question)]
                ),
                response.candidates[0].content,
                types.Content(
                    role="user",
                    parts=[function_response]
                )
            ],
            config=types.GenerateContentConfig(tools=tools)
        )

        print("\nTicketPilot's final reply:")
        print(response.text)

else:
    print("\nGemini's reply:", response.text)

