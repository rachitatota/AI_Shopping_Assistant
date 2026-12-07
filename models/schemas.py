from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
from math import isclose


class SearchCriteria(BaseModel):
    """Structured shopping requirements."""

    category: str = Field(
        description="Product category, such as headphones"
    )

    max_budget: float = Field(
        gt=0,
        description="Maximum amount the user wants to spend"
    )

    priorities: list[str] = Field(
        default_factory=list,
        description="Features important to the user"
    )

    feature_weights: Optional[dict[str, float]] = Field(
        default=None,
        description=(
            "Optional importance percentages for each priority. "
            "For example, battery_hours: 70 and "
            "microphone_quality: 30."
        )
    )

    @field_validator("feature_weights")
    @classmethod
    def validate_feature_weights(cls, weights):

        if weights is None:
            return weights

        for feature, weight in weights.items():

            if weight <= 0 or weight > 100:
                raise ValueError(
                    f"Weight for {feature} must be between 0 and 100."
                )

        total = sum(weights.values())

        if not isclose(total, 100.0, abs_tol=0.01):
            raise ValueError(
                f"Feature weights must total 100%. "
                f"Current total: {total}%"
            )

        return weights

class PartialSearchCriteria(BaseModel):
    category: Optional[str] = None
    max_budget: Optional[float] = None
    priorities: Optional[list[str]] = None
    feature_weights: Optional[dict[str, float]] = None

class Product(BaseModel):
    """Validated product information from the catalogue."""

    product_id: str
    name: str
    brand: str
    category: str
    price: float
    battery_hours: Optional[float] = None
    noise_cancellation: Optional[int] = None
    microphone_quality: Optional[int] = None
    comfort: Optional[int] = None
    rating: Optional[float] = None
    microphone_noise_cancellation: Optional[int] = None


class SearchResult(BaseModel):
    """Output from the Product Search Agent."""

    products: list[Product]
    total_found: int
    message: str
    category: str = ""
    priorities: list[str] = Field(default_factory=list)
    max_budget: Optional[float] = None
    feature_weights: Optional[dict[str, float]] = None


class ReviewAnalysis(BaseModel):
    product_id: str = Field(
        description="Unique product ID from the catalogue"
    )

    pros: list[str] = Field(
        default_factory=list,
        description="Positive points found in the supplied reviews"
    )

    cons: list[str] = Field(
        default_factory=list,
        description="Negative points found in the supplied reviews"
    )

    contradictions: list[str] = Field(
        default_factory=list,
        description="Different or conflicting opinions found across reviews"
    )

    overall_sentiment: Literal[
        "positive",
        "mixed",
        "negative",
        "insufficient_data"
    ] = Field(
        description="Overall sentiment based only on supplied review snippets"
    )

    summary: str = Field(
        description="Short summary of the supplied reviews"
    )

    reviews_analyzed: int = Field(
        ge=0,
        description="Number of review snippets analyzed"
    )


class ProductComparison(BaseModel):
    product_id: str
    name: str
    brand: str
    price: float

    specifications: dict[str, Optional[float]] = Field(
        default_factory=dict,
        description="Available product specifications"
    )

    review_analysis: Optional[ReviewAnalysis] = None


class ComparisonResult(BaseModel):
    category: str
    products_compared: int

    comparisons: list[ProductComparison] = Field(
        default_factory=list
    )

    comparison_summary: str

class FeatureScore(BaseModel):
    feature: str
    actual_value: Optional[float] = None
    normalized_score: float
    weight: float
    weighted_contribution: float

class ProductRecommendation(BaseModel):
    product_id: str
    name: str
    price: float
    score: float

    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)

    feature_scores: list[FeatureScore] = Field(
        default_factory=list,
        description="Individual feature scores and their weighted contributions"
    )


class RecommendationResult(BaseModel):
    recommended_product: ProductRecommendation
    ranked_products: list[ProductRecommendation]
    feature_weights: dict[str, float]
    explanation: str
    