from agents.recommendation import RecommendationAgent
from models.schemas import ProductComparison, ComparisonResult


def create_comparison():

    products = [
        ProductComparison(
            product_id="P001",
            name="Laptop A",
            brand="Brand A",
            price=700,
            specifications={
                "battery_hours": 14,
                "microphone_quality": 4
            }
        )
    ]

    return ComparisonResult(
        category="laptops",
        products_compared=1,
        comparisons=products,
        comparison_summary="Validation test"
    )


def run_test(test_name, priorities, weights=None):

    agent = RecommendationAgent()
    comparison = create_comparison()

    print(f"\n===== {test_name} =====")

    try:
        agent.recommend(
            comparison=comparison,
            priorities=priorities,
            feature_weights=weights
        )

        print("Unexpected success")

    except (ValueError, TypeError) as error:
        print("Validation correctly rejected input:")
        print(error)


if __name__ == "__main__":

    run_test(
        "TEST 1: INVALID PRIORITY",
        ["camera_quality"]
    )

    run_test(
        "TEST 2: NEGATIVE WEIGHT",
        ["battery_hours"],
        {"battery_hours": -0.5}
    )

    run_test(
        "TEST 3: ZERO WEIGHTS",
        ["battery_hours"],
        {"battery_hours": 0}
    )

    run_test(
        "TEST 4: WEIGHT FOR UNSUPPORTED PRIORITY",
        ["battery_hours"],
        {"microphone_quality": 0.5}
    )
