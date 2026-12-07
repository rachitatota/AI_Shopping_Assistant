from workflow.graph import build_shopping_graph
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.types import Command
import sqlite3

def display_search_criteria(final_state):

    search_result = final_state["search_result"]

    print("\n===== USER INPUT =====")
    print(final_state["user_request"])

    print("\n===== EXTRACTED SEARCH CRITERIA =====")
    print("Category:", search_result.category)
    print("Maximum Budget: ${:.2f}".format(
        search_result.max_budget
    ))
    print("Priorities:", search_result.priorities)

    print("Feature Weights:")

    if search_result.feature_weights:
        for feature, weight in search_result.feature_weights.items():
            print(f"   {feature}: {weight}%")
    else:
        print("   Equal weights (default)")


def display_recommendation(final_state):

    recommendation = final_state["recommendation_result"]

    print("\n===== PRODUCT RANKING =====")

    for rank, product in enumerate(
        recommendation.ranked_products,
        start=1
    ):
        print(
            f"\n{rank}. Product ID: {product.product_id}"
        )

        print(f"   Product Name: {product.name}")
        print(f"   Price: ${product.price:.2f}")
        print(f"   Score: {product.score}")

        print("\n   Feature Breakdown:")

        if not product.feature_scores:
            print("   No feature-level scores available.")

        for feature in product.feature_scores:

            print(
                f"\n   {feature.feature.replace('_', ' ').title()}:"
            )

            print(
                f"      Actual Value: {feature.actual_value}"
            )

            print(
                f"      Normalized Score: "
                f"{feature.normalized_score}/100"
            )

            print(
                f"      Weight: {feature.weight}%"
            )

            print(
                f"      Weighted Contribution: "
                f"{feature.weighted_contribution}"
            )

        print("\n   Strengths:", product.strengths)
        print("   Weaknesses:", product.weaknesses)

    # Explanation printed at the end
    print("\n" + "=" * 50)
    print("===== EXPLANATION =====")
    print(recommendation.explanation)

    # Final recommendation printed last
    print("\n" + "=" * 50)
    print("===== FINAL RECOMMENDATION =====")

    print(
        "Product ID:",
        recommendation.recommended_product.product_id
    )

    print(
        "Recommended Product:",
        recommendation.recommended_product.name
    )

    print(
        "Price: ${:.2f}".format(
            recommendation.recommended_product.price
        )
    )

    print(
        "Recommendation Score:",
        recommendation.recommended_product.score
    )

    print("=" * 50)


    
def handle_interrupts(shopping_graph, result, config):

    # Continue until the graph completes or reaches an ending node.
    while "__interrupt__" in result:

        interrupt_info = result["__interrupt__"][0].value
        message = interrupt_info["message"]

        # Approval interruption
        if "approve" in message.lower():

            # Display criteria and recommendation before approval.
            display_search_criteria(result)
            display_recommendation(result)

            print("\n===== HUMAN INPUT REQUIRED =====")
            print(message)

            while True:

                user_input = input(
                    "Enter approve or revise: "
                ).strip().lower()

                if user_input in ["approve", "revise"]:
                    break

                print("Please enter approve or revise.")

            resume_value = user_input

        # Revision interruption
        else:

            print("\n===== REVISION INPUT REQUIRED =====")
            print(message)

            resume_value = input(
                "\nEnter your revision request: "
            ).strip()

            while not resume_value:

                print("Revision request cannot be empty.")

                resume_value = input(
                    "\nEnter your revision request: "
                ).strip()

        # Resume the graph using the same thread ID.
        result = shopping_graph.invoke(
            Command(resume=resume_value),
            config=config
        )

    return result


def main():

    print("\n===== AI SHOPPING ASSISTANT =====")
    print("Type 'quit' to exit.")

    # Keep the same thread ID throughout this conversation.
    config = {
        "configurable": {
            "thread_id": "shopping-session-1"
        }
    }

    serde = JsonPlusSerializer(
        allowed_msgpack_modules=[
            ("models.schemas", "SearchResult"),
            ("models.schemas", "ComparisonResult"),
            ("models.schemas", "RecommendationResult"),
            ("models.schemas", "Product"),
            ("models.schemas", "ProductComparison"),
            ("models.schemas", "ProductRecommendation"),
            ("models.schemas", "ReviewAnalysis"),
            ("models.schemas", "FeatureScore")
        ]
    )

    conn = sqlite3.connect(
        "shopping_memory.sqlite",
        check_same_thread=False
    )

    checkpointer = SqliteSaver(
        conn,
        serde=serde
    )

    checkpointer.setup()

    shopping_graph = build_shopping_graph(
        checkpointer=checkpointer
    )

    try:

        while True:

            user_request = input(
                "\nWhat would you like to find? "
            ).strip()

            if user_request.lower() == "quit":
                print("Ending shopping session.")
                break

            if not user_request:
                continue

            result = shopping_graph.invoke(
                {"user_request": user_request},
                config=config
            )

            # Handle approval and revision interruptions.
            result = handle_interrupts(
                shopping_graph,
                result,
                config
            )

            final_state = result

            print("\n===== WORKFLOW RESULTS =====")
            print("Status:", final_state["status"])

            if final_state["status"] == "error":

                print("Error:", final_state.get("error"))
                continue

            if final_state["status"] == "no_products_found":

                print("Message:", final_state.get("error"))
                continue

            
    finally:

        conn.close()


if __name__ == "__main__":
    main()
