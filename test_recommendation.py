
from agents.product_search import ProductSearchAgent
from agents.comparison import ComparisonAgent
from agents.recommendation import RecommendationAgent


def main():

    # Step 1: Search products
    search_agent = ProductSearchAgent()

    # user_request = """
    # Find laptops under $1000.
    # I need good battery life and microphone quality.
    # """
    user_request = """
    Find laptops under $1000.
    I need good battery life and microphone quality.
    Battery life is 70% important and microphone quality is 30% important.
    """

    search_result = search_agent.search(user_request)

    if not search_result.products:
        print("No matching products found.")
        return

    # Step 2: Compare products
    comparison_agent = ComparisonAgent()

    comparison_result = comparison_agent.compare(
        products=search_result.products,
        category="laptops"
    )

    # Step 3: Generate recommendation
    recommendation_agent = RecommendationAgent()

    result = recommendation_agent.recommend(
    comparison=comparison_result,
    priorities=search_result.priorities,
    feature_weights=search_result.feature_weights
    )

    # Step 4: Display results
    print("\n===== RECOMMENDATION RESULTS =====")

    print("\nRecommended Product:")
    print("Name:", result.recommended_product.name)
    print("Price: $", result.recommended_product.price)
    print("Score:", result.recommended_product.score)

    print("\n===== PRODUCT RANKING =====")

    for rank, product in enumerate(
        result.ranked_products,
        start=1
    ):
        print(f"\nRank {rank}: {product.name}")
        print("Price: $", product.price)
        print("Score:", product.score)

        print("Strengths:")
        for strength in product.strengths:
            print("-", strength)

        print("Weaknesses:")
        for weakness in product.weaknesses:
            print("-", weakness)

    print("\n===== FEATURE WEIGHTS =====")

    for feature, weight in result.feature_weights.items():
        print(f"{feature}: {weight * 100:.1f}%")

    print("\n===== RECOMMENDATION EXPLANATION =====")
    print(result.explanation)


if __name__ == "__main__":
    main()
