from models.schemas import (
    Product,
    ProductComparison,
    ComparisonResult
)

from agents.review_analyzer import ReviewAnalyzerAgent


# Features relevant to each product category.
CATEGORY_FEATURES = {
    "headphones": [
        "battery_hours",
        "noise_cancellation",
        "microphone_quality",
        "comfort",
        "rating"
    ],
    "laptops": [
        "battery_hours",
        "microphone_quality",
        "microphone_noise_cancellation",
        "comfort",
        "rating"
    ],
    "smartphones": [
        "battery_hours",
        "microphone_quality",
        "comfort",
        "rating"
    ],
    "smartwatches": [
        "battery_hours",
        "comfort",
        "rating"
    ]
}


class ComparisonAgent:

    def __init__(self):
        self.review_analyzer = ReviewAnalyzerAgent()

    def compare(
        self,
        products: list[Product],
        category: str
    ) -> ComparisonResult:

        # Step 1: Validate the input
        if not products:
            raise ValueError(
                "No products were provided for comparison."
            )

        if len(products) > 5:
            raise ValueError(
                "A maximum of 5 products can be compared."
            )

        # Step 2: Identify the relevant features
        category = category.strip().lower()

        features = CATEGORY_FEATURES.get(
            category,
            [
                "battery_hours",
                "microphone_quality",
                "comfort",
                "rating"
            ]
        )

        comparisons = []

        # Step 3: Compare each product
        for product in products:

            product_data = product.model_dump()

            specifications = {
                feature: product_data.get(feature)
                for feature in features
                if product_data.get(feature) is not None
            }

            # Step 4: Analyze the supplied reviews
            review_analysis = self.review_analyzer.analyze(
                product.product_id
            )

            # Step 5: Create a structured comparison
            product_comparison = ProductComparison(
                product_id=product.product_id,
                name=product.name,
                brand=product.brand,
                price=product.price,
                specifications=specifications,
                review_analysis=review_analysis
            )

            comparisons.append(product_comparison)

        # Step 6: Create a comparison summary
        review_count = sum(
            item.review_analysis.reviews_analyzed
            for item in comparisons
            if item.review_analysis is not None
        )

        summary = (
            f"Compared {len(comparisons)} products in the {category} category. "
            f"Relevant specifications were collected for each product. "
            f"A total of {review_count} supplied review snippets "
            f"were analyzed. Missing specifications and unavailable "
            f"reviews are not treated as zero or negative values."
        )

        # Step 7: Return the validated comparison
        return ComparisonResult(
            category=category,
            products_compared=len(comparisons),
            comparisons=comparisons,
            comparison_summary=summary
        )