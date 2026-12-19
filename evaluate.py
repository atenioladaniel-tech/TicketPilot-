
import json
import time
from pathlib import Path

from main import process_ticket

EVAL_FILE = Path(__file__).parent / "eval_tickets.json"

def run_evaluations():
    with open(EVAL_FILE, "r", encoding="utf-8") as file:
        tickets = json.load(file)

    total = len(tickets)
    category_passes = 0
    policy_passes = 0
    overall_passes = 0

    print("\n========== TICKETPILOT EVALUATION ==========\n")

    for ticket in tickets:
        ticket_id = ticket["id"]
        expected_category = ticket["expected_category"]
        expected_topics = ticket["expected_policy_topics"]

        try:
            time.sleep(45)
            result = process_ticket(ticket)

            actual_category = result.get("category", "unknown")
            actual_sources = result.get("policy_sources", [])

            category_ok = actual_category == expected_category

            policy_ok = all(
                topic in actual_sources
                for topic in expected_topics
            )

            if category_ok:
                category_passes += 1

            if policy_ok:
                policy_passes += 1

            if category_ok and policy_ok:
                overall_passes += 1

            status = "PASS" if category_ok and policy_ok else "FAIL"

            print(f"\nTicket: {ticket_id}")
            print(f"Expected category: {expected_category}")
            print(f"Actual category: {actual_category}")
            print(f"Expected policy topics: {expected_topics}")
            print(f"Retrieved policy sources: {actual_sources}")
            print(f"Result: {status}")

        except Exception as error:
            print(f"\nTicket: {ticket_id}")
            print(f"Result: ERROR")
            print(f"Reason: {error}")

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total tickets: {total}")
    print(f"Category accuracy: {category_passes}/{total} ({category_passes / total * 100:.1f}%)")
    print(f"Policy accuracy: {policy_passes}/{total} ({policy_passes / total * 100:.1f}%)")
    print(f"Overall pass rate: {overall_passes}/{total} ({overall_passes / total * 100:.1f}%)")
    print("=========================================\n")

if __name__ == "__main__":
    run_evaluations()