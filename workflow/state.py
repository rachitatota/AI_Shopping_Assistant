from typing import Optional, TypedDict

from models.schemas import (
    SearchResult,
    ComparisonResult,
    RecommendationResult
)


class ShoppingState(TypedDict):

    # Original user request
    user_request: str

    # Results from Product Search Agent
    search_result: Optional[SearchResult]

    # Results from Comparison Agent
    comparison_result: Optional[ComparisonResult]

    # Results from Recommendation Agent
    recommendation_result: Optional[RecommendationResult]

    # Extracted user preferences
    category: Optional[str]
    max_budget: Optional[float]
    priorities: list[str]
    feature_weights: Optional[dict[str, float]]

    # Human approval and revision
    approval_decision: Optional[str]
    revision_request: Optional[str]

    # Workflow status
    status: str
    error: Optional[str]
