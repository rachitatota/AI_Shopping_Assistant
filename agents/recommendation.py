from math import isfinite

from models.schemas import (
    ComparisonResult,
    FeatureScore,
    ProductRecommendation,
    RecommendationResult
)


# Features where a higher value is better.
HIGHER_IS_BETTER = {
    "battery_hours",
    "microphone_quality",
    "microphone_noise_cancellation",
    "noise_cancellation",
    "comfort",
    "rating"
}

# Features where a lower value is better.
LOWER_IS_BETTER = {
    "price"
}


class RecommendationAgent:

    def recommend(
        self,
        comparison: ComparisonResult,
        priorities: list[str],
        feature_weights: dict[str, float] | None = None
    ) -> RecommendationResult:

        # Step 1: Validate input
        if not comparison.comparisons:
            raise ValueError(
                "No products available for recommendation."
            )

        if not priorities:
            raise ValueError(
                "At least one product priority is required."
            )

        priorities = list(dict.fromkeys(
            priority.strip().lower()
            for priority in priorities
        ))

        supported_features = (
            HIGHER_IS_BETTER | LOWER_IS_BETTER
        )

        invalid_features = [
            feature for feature in priorities
            if feature not in supported_features
        ]

        if invalid_features:
            raise ValueError(
                f"Unsupported priorities: {invalid_features}"
            )

        # Step 2: Prepare feature weights
        if feature_weights is None:
            # Default to equal weights.
            weights = {
                feature: 1.0
                for feature in priorities
            }

        else:
            # Normalize weight feature names.
            feature_weights = {
                feature.strip().lower(): weight
                for feature, weight in feature_weights.items()
            }

            # Every priority must have a weight.
            if set(feature_weights) != set(priorities):
                raise ValueError(
                    "A weight must be provided for every priority."
                )

            weights = feature_weights.copy()

            # Validate individual weights.
            if any(
                not isfinite(weight) or weight <= 0
                for weight in weights.values()
            ):
                raise ValueError(
                    "Feature weights must be positive finite numbers."
                )

            # Custom weights must total 100%.
            total_percentage = sum(weights.values())

            if abs(total_percentage - 100.0) > 0.01:
                raise ValueError(
                    "Feature weights must add up to 100%."
                )

        # Normalize weights so they add up to 1.
        total_weight = sum(weights.values())

        weights = {
            feature: weight / total_weight
            for feature, weight in weights.items()
        }

        # Step 3: Collect available values for each feature
        feature_values = {}

        for feature in priorities:

            values = []

            for product in comparison.comparisons:

                if feature == "price":
                    value = product.price
                else:
                    value = product.specifications.get(feature)

                if value is not None:
                    values.append(float(value))

            if not values:
                raise ValueError(
                    f"No products have data for priority: {feature}"
                )

            feature_values[feature] = values

        # Step 4: Normalize each feature to a 0–1 score
        feature_ranges = {}

        for feature, values in feature_values.items():

            feature_ranges[feature] = (
                min(values),
                max(values)
            )

        def calculate_feature_score(
            feature: str,
            value: float
        ) -> float:

            minimum, maximum = feature_ranges[feature]

            # All products have the same value.
            if maximum == minimum:
                return 1.0

            if feature in HIGHER_IS_BETTER:
                return (
                    (value - minimum) /
                    (maximum - minimum)
                )

            # Lower price receives a higher score.
            return (
                (maximum - value) /
                (maximum - minimum)
            )

        # Step 5: Calculate weighted scores and feature explanations
        recommendations = []

        for product in comparison.comparisons:

            available_features = {}

            available_weight = 0.0

            # Identify available specifications.
            for feature, weight in weights.items():

                if feature == "price":
                    value = product.price
                else:
                    value = product.specifications.get(feature)

                # Missing specifications are excluded.
                if value is None:
                    continue

                feature_score = calculate_feature_score(
                    feature,
                    float(value)
                )

                available_features[feature] = {
                    "actual_value": float(value),
                    "normalized_score": feature_score,
                    "original_weight": weight
                }

                available_weight += weight

            if available_weight == 0:
                raise ValueError(
                    f"No priority specifications available "
                    f"for {product.name}."
                )

            # Calculate feature-level scores and contributions.
            feature_scores = []

            weighted_total = 0.0

            for feature, details in available_features.items():

                # Adjust weight based on available specifications.
                adjusted_weight = (
                    details["original_weight"] /
                    available_weight
                )

                normalized_score = (
                    details["normalized_score"] * 100
                )

                weighted_contribution = (
                    normalized_score * adjusted_weight
                )

                weighted_total += weighted_contribution

                feature_scores.append(
                    FeatureScore(
                        feature=feature,
                        actual_value=details["actual_value"],
                        normalized_score=round(
                            normalized_score, 2
                        ),
                        weight=round(
                            adjusted_weight * 100, 2
                        ),
                        weighted_contribution=round(
                            weighted_contribution, 2
                        )
                    )
                )

            # Final score is the sum of feature contributions.
            final_score = weighted_total

            # Step 6: Identify strengths and weaknesses
            strengths = []
            weaknesses = []

            for feature, details in available_features.items():

                feature_score = details["normalized_score"]

                if feature_score >= 0.75:
                    strengths.append(
                        f"Strong {feature.replace('_', ' ')}"
                    )

                elif feature_score <= 0.25:
                    weaknesses.append(
                        f"Lower {feature.replace('_', ' ')} "
                        f"compared with other products"
                    )

            # Include supplied review feedback.
            review = product.review_analysis

            if review is not None:
                strengths.extend(review.pros[:2])
                weaknesses.extend(review.cons[:2])

            recommendations.append(
                ProductRecommendation(
                    product_id=product.product_id,
                    name=product.name,
                    price=product.price,
                    score=round(final_score, 2),
                    strengths=list(dict.fromkeys(strengths)),
                    weaknesses=list(dict.fromkeys(weaknesses)),
                    feature_scores=feature_scores
                )
            )

        # Step 7: Rank products
        recommendations.sort(
            key=lambda item: (
                -item.score,
                item.price,
                item.name
            )
        )

        winner = recommendations[0]

        # Step 8: Generate a transparent explanation
        weight_description = ", ".join(
            f"{feature.replace('_', ' ')} "
            f"({weight * 100:.0f}%)"
            for feature, weight in weights.items()
        )

        explanation = (
            f"{winner.name} is the recommended product because "
            f"it achieved the highest weighted score of "
            f"{winner.score}/100. "
            f"The scoring priorities were: {weight_description}. "
            f"Scores use normalized catalogue specifications. "
            f"Missing feature values are excluded and the remaining "
            f"weights are adjusted for each product. "
            f"Review feedback is displayed separately and does not "
            f"affect numerical scores."
        )

        # Convert normalized weights back to percentages.
        display_weights = {
            feature: round(weight * 100, 2)
            for feature, weight in weights.items()
        }

        # Step 9: Return structured results
        return RecommendationResult(
            recommended_product=winner,
            ranked_products=recommendations,
            feature_weights=display_weights,
            explanation=explanation
        )
