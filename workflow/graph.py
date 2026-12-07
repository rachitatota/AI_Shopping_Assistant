
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from workflow.state import ShoppingState

from agents.product_search import ProductSearchAgent
from agents.comparison import ComparisonAgent
from agents.recommendation import RecommendationAgent


# Initialize agents
search_agent = ProductSearchAgent()
comparison_agent = ComparisonAgent()
recommendation_agent = RecommendationAgent()


# Node 1: Product Search
def search_node(state: ShoppingState):

    print("\n===== WORKFLOW: PRODUCT SEARCH =====")

    try:
        search_result = search_agent.search(
            user_request=state["user_request"],
            remembered_preferences={
                "category": state.get("category"),
                "max_budget": state.get("max_budget"),
                "priorities": state.get("priorities", []),
                "feature_weights": state.get("feature_weights")
            }
        )

        return {
            "search_result": search_result,
            "comparison_result": None,
            "recommendation_result": None,
            "category": search_result.category,
            "max_budget": search_result.max_budget,
            "priorities": search_result.priorities,
            "feature_weights": search_result.feature_weights,
            "status": (
                "products_found"
                if search_result.products
                else "no_products_found"
            ),
            "error": None
        }

    except Exception as e:

        return {
            "status": "error",
            "error": str(e)
        }


# Node 2: Comparison
def comparison_node(state: ShoppingState):

    print("\n===== WORKFLOW: PRODUCT COMPARISON =====")

    try:
        comparison_result = comparison_agent.compare(
            products=state["search_result"].products,
            category=state["category"]
        )

        return {
            "comparison_result": comparison_result,
            "status": "comparison_completed",
            "error": None
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


def route_after_comparison(
    state: ShoppingState
) -> Literal["recommend", "error"]:

    if state["status"] == "error":
        return "error"

    return "recommend"


# Node 3: Recommendation
def recommendation_node(state: ShoppingState):

    print("\n===== WORKFLOW: PRODUCT RECOMMENDATION =====")

    try:
        result = recommendation_agent.recommend(
            comparison=state["comparison_result"],
            priorities=state["priorities"],
            feature_weights=state.get("feature_weights")
        )

        return {
            "recommendation_result": result,
            "status": "completed",
            "error": None
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


def route_after_recommendation(
    state: ShoppingState
) -> Literal["approval", "error"]:

    if state["status"] == "error":
        return "error"

    return "approval"


# Node 4: Human Approval
def approval_node(state: ShoppingState):

    decision = interrupt({
        "message": (
            "Do you approve the recommendation? "
            "Resume with 'approve' or 'revise'."
        )
    })

    print("\n===== WORKFLOW: HUMAN APPROVAL =====")

    decision = str(decision).strip().lower()

    if decision == "approve":
        return {
            "approval_decision": decision,
            "status": "approved",
            "error": None
        }

    if decision == "revise":
        return {
            "approval_decision": decision,
            "status": "revision_requested",
            "error": None
        }

    return {
        "approval_decision": decision,
        "status": "error",
        "error": "Invalid approval decision. Enter 'approve' or 'revise'."
    }


def route_after_approval(
    state: ShoppingState
) -> Literal["approved", "revise", "error"]:

    if state["status"] == "approved":
        return "approved"

    if state["status"] == "revision_requested":
        return "revise"

    return "error"


# Node 5: Approved
def approval_complete_node(state: ShoppingState):

    print("\n===== WORKFLOW: RECOMMENDATION APPROVED =====")

    return {
        "status": "completed",
        "error": None
    }


# Node 6: Collect Revision Request
def revision_requested_node(state: ShoppingState):

    revision = interrupt({
        "message": (
            "What would you like to change? "
            "For example, change the budget, priorities, "
            "or feature importance percentages."
        )
    })

    print("\n===== WORKFLOW: REVISION REQUESTED =====")

    revision = str(revision).strip()

    if not revision:
        return {
            "status": "error",
            "error": "Revision request cannot be empty."
        }

    return {
        "revision_request": revision,
        "user_request": revision,
        "status": "revision_received",
        "error": None
    }


def route_after_revision(
    state: ShoppingState
) -> Literal["search", "error"]:

    if state["status"] == "revision_received":
        return "search"

    return "error"


# Conditional routing after product search
def route_after_search(
    state: ShoppingState
) -> Literal["compare", "no_products", "error"]:

    if state["status"] == "error":
        return "error"

    if state["status"] == "no_products_found":
        return "no_products"

    return "compare"


# Node 7: No Matching Products
def no_products_node(state: ShoppingState):

    print("\n===== WORKFLOW: NO MATCHING PRODUCTS =====")

    return {
        "status": "no_products_found",
        "error": "No products matched your category and budget."
    }


# Node 8: Error Handling
def error_node(state: ShoppingState):

    print("\n===== WORKFLOW: ERROR HANDLING =====")

    return {
        "status": "error",
        "error": state.get(
            "error",
            "An unexpected error occurred."
        )
    }


# Build LangGraph workflow
def build_shopping_graph(checkpointer=None):

    workflow = StateGraph(ShoppingState)

    workflow.add_node("search", search_node)
    workflow.add_node("compare", comparison_node)
    workflow.add_node("recommend", recommendation_node)
    workflow.add_node("no_products", no_products_node)
    workflow.add_node("error", error_node)
    workflow.add_node("approval", approval_node)
    workflow.add_node("approved", approval_complete_node)
    workflow.add_node("revise", revision_requested_node)

    workflow.add_edge(START, "search")

    workflow.add_conditional_edges(
        "search",
        route_after_search,
        {
            "compare": "compare",
            "no_products": "no_products",
            "error": "error"
        }
    )

    workflow.add_conditional_edges(
        "compare",
        route_after_comparison,
        {
            "recommend": "recommend",
            "error": "error"
        }
    )

    workflow.add_conditional_edges(
        "recommend",
        route_after_recommendation,
        {
            "approval": "approval",
            "error": "error"
        }
    )

    workflow.add_conditional_edges(
        "approval",
        route_after_approval,
        {
            "approved": "approved",
            "revise": "revise",
            "error": "error"
        }
    )

    workflow.add_conditional_edges(
        "revise",
        route_after_revision,
        {
            "search": "search",
            "error": "error"
        }
    )

    workflow.add_edge("approved", END)
    workflow.add_edge("no_products", END)
    workflow.add_edge("error", END)

    return workflow.compile(checkpointer=checkpointer)
