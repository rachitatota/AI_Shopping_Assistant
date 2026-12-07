from agents.review_analyzer import ReviewAnalyzerAgent


def main():

    agent = ReviewAnalyzerAgent()

    # Test product: ApexBook 14
    product_id = "P007"

    print("\n===== REVIEW ANALYZER TEST =====")

    print("Analyzing product:", product_id)
    
    result = agent.analyze(product_id)

    print("\n===== REVIEW ANALYSIS RESULTS =====")

    print("Product ID:", result.product_id)

    print("\nReviews analyzed:", result.reviews_analyzed)

    print("\nOverall sentiment:", result.overall_sentiment)

    print("\n===== PROS =====")

    for pro in result.pros:
        print("-", pro)

    print("\n===== CONS =====")

    for con in result.cons:
        print("-", con)

    print("\n===== CONTRADICTIONS =====")

    for contradiction in result.contradictions:
        print("-", contradiction)

    print("\n===== SUMMARY =====")

    print(result.summary)


if __name__ == "__main__":
    main()