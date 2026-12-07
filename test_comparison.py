from agents.product_search import ProductSearchAgent
from agents.comparison import ComparisonAgent


def main():

    # Step 1: Search for products
    search_agent = ProductSearchAgent()

    user_request = """
    Find laptops under $1000.
    I need good battery life and microphone quality.
    """

    search_result = search_agent.search(user_request)

    print("\n===== PRODUCT SEARCH RESULTS =====")
    print("Products found:", search_result.total_found)

    if not search_result.products:
        print("No matching products found.")
        return

    # Step 2: Compare the products
    comparison_agent = ComparisonAgent()

    result = comparison_agent.compare(
        products=search_result.products,
        category="laptops"
    )

    # Step 3: Display comparison results
    print("\n===== PRODUCT COMPARISON RESULTS =====")

    print("Category:", result.category)
    print("Products compared:", result.products_compared)

    for item in result.comparisons:

        print("\n================================")
        print("Product:", item.name)
        print("Brand:", item.brand)
        print("Price: $", item.price)

        print("\n--- SPECIFICATIONS ---")

        for feature, value in item.specifications.items():
            print(f"{feature}: {value}")

        print("\n--- REVIEW ANALYSIS ---")

        review = item.review_analysis

        print("Reviews analyzed:", review.reviews_analyzed)
        print("Overall sentiment:", review.overall_sentiment)

        print("Pros:")
        for pro in review.pros:
            print("-", pro)

        print("Cons:")
        for con in review.cons:
            print("-", con)

        print("Contradictions:")
        for contradiction in review.contradictions:
            print("-", contradiction)

        print("Summary:")
        print(review.summary)

    print("\n===== COMPARISON SUMMARY =====")
    print(result.comparison_summary)


if __name__ == "__main__":
    main()