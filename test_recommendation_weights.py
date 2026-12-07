from agents.recommendation import RecommendationAgent
from models.schemas import (
    ComparisonResult,
    ProductComparison
)


# Create sample comparison data
comparison = ComparisonResult(
    category="laptops",
    products_compared=2,
    comparisons=[
        ProductComparison(
            product_id="L001",
            name="Laptop A",
            brand="Brand A",
            price=700,
            specifications={
                "battery_hours": 14,
                "microphone_quality": 3
            }
        ),
        ProductComparison(
            product_id="L002",
            name="Laptop B",
            brand="Brand B",
            price=900,
            specifications={
                "battery_hours": 10,
                "microphone_quality": 5
            }
        )
    ],
    comparison_summary="Two laptops compared."
)


# Initialize recommendation agent
agent = RecommendationAgent()


# Generate recommendation
result = agent.recommend(
    comparison=comparison,
    priorities=[
        "battery_hours",
        "microphone_quality"
    ],
    feature_weights={
        "battery_hours": 70,
        "microphone_quality": 30
    }
)


# Display returned weights
print("\n===== RETURNED FEATURE WEIGHTS =====")
print(result.feature_weights)


# Validate returned percentages
assert result.feature_weights == {
    "battery_hours": 70.0,
    "microphone_quality": 30.0
}

print("\nPASS: Recommendation returned percentages correctly.")
