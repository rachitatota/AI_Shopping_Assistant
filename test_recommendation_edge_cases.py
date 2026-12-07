from models.schemas import (
    ProductComparison,
    ComparisonResult
)

from agents.recommendation import RecommendationAgent


def create_comparison(products):
    return ComparisonResult(
        category="laptops",
        products_compared=len(products),
        comparisons=products,
        comparison_summary="Edge-case test comparison"
    )


def test_missing_specifications():

    print("\n===== TEST 1: MISSING SPECIFICATIONS =====")

    products = [
        ProductComparison(
            product_id="P001",
            name="Laptop A",
            brand="Brand A",
            price=700,
            specifications={
                "battery_hours": 14,
                "microphone_quality": None
            }
        ),
        ProductComparison(
            product_id="P002",
            name="Laptop B",
            brand="Brand B",
            price=800,
            specifications={
                "battery_hours": 10,
                "microphone_quality": 3
            }
        ),
        ProductComparison(
            product_id="P003",
            name="Laptop C",
            brand="Brand C",
            price=900,
            specifications={
                "battery_hours": 12,
                "microphone_quality": 5
            }
        )
    ]

    comparison = create_comparison(products)

    agent = RecommendationAgent()

    result = agent.recommend(
        comparison=comparison,
        priorities=[
            "battery_hours",
            "microphone_quality"
        ],
        feature_weights={
            "battery_hours": 0.5,
            "microphone_quality": 0.5
        }
    )

    for product in result.ranked_products:
        print(
            f"{product.name}: "
            f"{product.score}/100"
        )

    print("\nRecommended:", result.recommended_product.name)


def test_equal_scores():

    print("\n===== TEST 2: EQUAL SCORES =====")

    products = [
        ProductComparison(
            product_id="P004",
            name="Laptop C",
            brand="Brand C",
            price=900,
            specifications={
                "battery_hours": 12,
                "microphone_quality": 4
            }
        ),
        ProductComparison(
            product_id="P005",
            name="Laptop A",
            brand="Brand A",
            price=700,
            specifications={
                "battery_hours": 12,
                "microphone_quality": 4
            }
        ),
        ProductComparison(
            product_id="P006",
            name="Laptop B",
            brand="Brand B",
            price=800,
            specifications={
                "battery_hours": 12,
                "microphone_quality": 4
            }
        )
    ]

    comparison = create_comparison(products)

    agent = RecommendationAgent()

    result = agent.recommend(
        comparison=comparison,
        priorities=[
            "battery_hours",
            "microphone_quality"
        ]
    )

    for rank, product in enumerate(
        result.ranked_products,
        start=1
    ):
        print(
            f"Rank {rank}: {product.name} "
            f"- ${product.price} "
            f"- Score: {product.score}"
        )

    print("\nRecommended:", result.recommended_product.name)


if __name__ == "__main__":
    test_missing_specifications()
    test_equal_scores()
