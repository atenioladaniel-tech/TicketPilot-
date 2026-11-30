
from policy_search import search_policy_docs

MIN_POLICY_SCORE = 0.65

def test_policy_question(query):
    print("\n" + "=" * 55)
    print("QUESTION:", query)
    print("=" * 55)

    results = search_policy_docs(query, top_k=3)

    relevant = [
        item for item in results
        if item.get("score", 0) >= MIN_POLICY_SCORE
    ]

    for item in results:
        print(
            f"\nSource: {item.get('source')}"
            f"\nScore: {item.get('score'):.4f}"
        )

    if not relevant:
        print("\nSAFE RESPONSE:")
        print(
            "I cannot confirm this information from "
            "the available company policy documents. "
            "Please contact human support."
        )
    else:
        print("\nPOLICY INFORMATION FOUND:")
        for item in relevant:
            print("Source:", item.get("source"))
            print("Policy:", item.get("text"))

# Test 1: Information not covered by our policies
test_policy_question(
    "What are your customer support working hours?"
)

# Test 2: Information covered by our policies
test_policy_question(
    "How many days does a customer have to request a refund?"
)
