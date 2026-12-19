
import json
import logging
import uuid

from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from main import process_ticket


# ==========================================
# 1. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="TicketPilot API",
    description="AI-powered customer support triage API",
    version="4.0.0"
)


# ==========================================
# 2. REQUEST VALIDATION
# ==========================================

class TicketRequest(BaseModel):

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4())
    )

    subject: str
    body: str
    customer_email: str = ""
    order_id: str = ""

    @field_validator("subject", "body")
    @classmethod
    def validate_text(cls, value):

        if not value or not value.strip():
            raise ValueError("This field cannot be empty.")

        return value.strip()


# ==========================================
# 3. REQUEST LOGGING
# ==========================================

LOG_FILE = Path(__file__).parent / "request_logs.jsonl"


def log_request(ticket_id, category, tools_called):

    log_entry = {
        "ticket_id": ticket_id,
        "category": category,
        "tools_called": tools_called,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    with open(LOG_FILE, "a", encoding="utf-8") as file:

        file.write(json.dumps(log_entry) + "\n")


# ==========================================
# 4. POLICY-RELATED TICKET DETECTION
# ==========================================

def is_policy_related(ticket):

    text = (
        ticket["subject"] + " " + ticket["body"]
    ).lower()

    keywords = [
        "refund",
        "return",
        "shipping",
        "delivery",
        "cancellation",
        "cancel",
        "policy",
        "deadline",
        "warranty"
    ]

    return any(word in text for word in keywords)


# ==========================================
# 5. MAIN TRIAGE ENDPOINT
# ==========================================

@app.post("/triage")
def triage_ticket(ticket: TicketRequest):

    ticket_data = ticket.model_dump()

    try:

        # Run the existing TicketPilot agent
        result = process_ticket(ticket_data)

        category = result.get("category", "unknown")

        tools_called = result.get("tools_called", [])

        policy_sources = result.get("policy_sources", [])

        reply = result.get("reply")

        # ======================================
        # 6. SAFETY GUARDRAILS
        # ======================================

        escalation_reasons = []

        valid_categories = [
            "billing",
            "shipping",
            "bug",
            "other"
        ]

        if category not in valid_categories:

            escalation_reasons.append(
                "Category could not be reliably determined."
            )

        if "classify_ticket_category" not in tools_called:

            escalation_reasons.append(
                "Classification tool was not successfully called."
            )

        # Confidence check
        # Uses the agent's confidence if available.
        # Otherwise, uses a conservative reliability estimate.

        confidence = result.get("confidence")

        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):

            if (
                category in valid_categories
                and "classify_ticket_category" in tools_called
            ):
                confidence = 0.80
            else:
                confidence = 0.30

        if confidence < 0.60:

            escalation_reasons.append(
                "Agent confidence is below the required threshold."
            )

        # Policy grounding check

        if is_policy_related(ticket_data):

            if not tools_called:

                escalation_reasons.append(
                    "No tools were called for a policy-related ticket."
                )

            elif "search_policy_docs" not in tools_called:

                escalation_reasons.append(
                    "Policy retrieval was not attempted."
                )

            elif not policy_sources:

                escalation_reasons.append(
                    "No supporting policy source was retrieved."
                )

        if not reply:

            escalation_reasons.append(
                "No customer reply was generated."
            )

        # ======================================
        # 7. ESCALATION DECISION
        # ======================================

        escalated = len(escalation_reasons) > 0

        if escalated:

            outcome = "escalate_to_human"

            safe_reply = (
                "This ticket requires human review because "
                "the available information is insufficient "
                "to provide a reliable response."
            )

        else:

            outcome = "triaged"

            safe_reply = reply

        # ======================================
        # 8. SAVE REQUEST LOG
        # ======================================

        log_request(
            ticket_data["id"],
            category,
            tools_called
        )

        # ======================================
        # 9. API RESPONSE
        # ======================================

        return {
            "ticket_id": ticket_data["id"],
            "category": category,
            "confidence": confidence,
            "outcome": outcome,
            "escalated": escalated,
            "escalation_reasons": escalation_reasons,
            "reply": safe_reply,
            "tools_called": tools_called,
            "policy_sources": policy_sources
        }

    except Exception:

        logging.exception("TicketPilot processing failed")

        raise HTTPException(
            status_code=503,
            detail=(
                "TicketPilot is temporarily unable "
                "to process this ticket. Please try again."
            )
        )


# ==========================================
# 10. ROOT ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to TicketPilot API",
        "version": "4.0.0",
        "status": "running",
        "endpoint": "/triage",
        "documentation": "/docs"
    }