
import streamlit as st
import sqlite3
import uuid

from workflow.graph import build_shopping_graph
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.types import Command


# ---------------------------------
# Page Configuration
# ---------------------------------

st.set_page_config(
    page_title="AI Shopping Assistant",
    page_icon="🛍️",
    layout="wide"
)


# ---------------------------------
# Initialize LangGraph
# ---------------------------------

@st.cache_resource
def initialize_shopping_graph():

    serde = JsonPlusSerializer(
        allowed_msgpack_modules=[
            ("models.schemas", "SearchResult"),
            ("models.schemas", "ComparisonResult"),
            ("models.schemas", "RecommendationResult"),
            ("models.schemas", "Product"),
            ("models.schemas", "ProductComparison"),
            ("models.schemas", "ProductRecommendation"),
            ("models.schemas", "ReviewAnalysis"),
            ("models.schemas", "FeatureScore")
        ]
    )

    conn = sqlite3.connect(
        "shopping_memory.sqlite",
        check_same_thread=False
    )

    checkpointer = SqliteSaver(
        conn,
        serde=serde
    )

    checkpointer.setup()

    shopping_graph = build_shopping_graph(
        checkpointer=checkpointer
    )

    return shopping_graph


shopping_graph = initialize_shopping_graph()


# ---------------------------------
# Session State
# ---------------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "result" not in st.session_state:
    st.session_state.result = None

if "user_request" not in st.session_state:
    st.session_state.user_request = ""


config = {
    "configurable": {
        "thread_id": st.session_state.thread_id
    }
}


# ---------------------------------
# Display Search Criteria
# ---------------------------------

def display_search_criteria(result):

    search_result = result.get("search_result")

    if not search_result:
        return

    st.subheader("Extracted Search Criteria")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Category",
            search_result.category
        )

    with col2:
        st.metric(
            "Maximum Budget",
            f"${search_result.max_budget:,.2f}"
        )

    st.write("**Priorities:**", ", ".join(search_result.priorities))

    st.write("**Feature Weights:**")

    if search_result.feature_weights:

        st.dataframe(
            [
                {
                    "Feature": feature.replace("_", " ").title(),
                    "Weight": f"{weight}%"
                }
                for feature, weight
                in search_result.feature_weights.items()
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Equal weights (default)")


# ---------------------------------
# Display Product Comparison
# ---------------------------------

def display_comparison(result):

    comparison_result = result.get("comparison_result")

    if not comparison_result:
        return

    st.subheader("Product Comparison")

    for product in comparison_result.comparisons:

        with st.expander(
            f"{product.product_id} - {product.name}"
        ):

            st.write("**Brand:**", product.brand)
            st.write("**Price:**", f"${product.price:,.2f}")

            st.write("**Specifications:**")

            st.json(product.specifications)

            if product.review_analysis:

                review = product.review_analysis

                st.write("**Review Analysis**")

                st.write(
                    "Overall Sentiment:",
                    review.overall_sentiment
                )

                st.write("Pros:", review.pros)
                st.write("Cons:", review.cons)
                st.write("Summary:", review.summary)



# ---------------------------------
# Display Recommendations
# ---------------------------------

def display_recommendation(result):

    recommendation = result.get("recommendation_result")

    if not recommendation:
        return

    recommended = recommendation.recommended_product

    # ---------------------------------
    # 1. Product Ranking
    # ---------------------------------

    st.subheader("Product Ranking")

    ranking_data = []

    for rank, product in enumerate(
        recommendation.ranked_products,
        start=1
    ):

        ranking_data.append({
            "Rank": rank,
            "Product ID": product.product_id,
            "Product Name": product.name,
            "Price": f"${product.price:,.2f}",
            "Score": round(product.score, 2)
        })

    st.dataframe(
        ranking_data,
        use_container_width=True,
        hide_index=True
    )

    # ---------------------------------
    # 2. Feature Breakdown
    # ---------------------------------

    st.subheader("Feature Breakdown")

    for product in recommendation.ranked_products:

        with st.expander(
            f"{product.product_id} - {product.name}"
        ):

            if product.feature_scores:

                feature_data = []

                for feature in product.feature_scores:

                    feature_data.append({
                        "Feature": feature.feature.replace(
                            "_", " "
                        ).title(),
                        "Actual Value": feature.actual_value,
                        "Normalized Score": feature.normalized_score,
                        "Weight": f"{feature.weight}%",
                        "Weighted Contribution": round(
                            feature.weighted_contribution, 2
                        )
                    })

                st.dataframe(
                    feature_data,
                    use_container_width=True,
                    hide_index=True
                )

            st.write("**Strengths:**", product.strengths)
            st.write("**Weaknesses:**", product.weaknesses)

  
    # ---------------------------------
    # 3. Final Recommendation
    # ---------------------------------

    st.subheader("Final Recommendation")

    st.success("Recommended Product")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Product ID", recommended.product_id)

    with col2:
        st.metric("Product", recommended.name)

    with col3:
        st.metric("Price", f"${recommended.price:,.2f}")

    st.metric(
        "Recommendation Score",
        f"{recommended.score:.2f}/100"
    )

    # ---------------------------------
    # 4. Explanation
    # ---------------------------------
    
    st.write("**Explanation:**")
    st.write(recommendation.explanation)

# ---------------------------------
# Display Workflow Results
# ---------------------------------

def display_workflow_results(result):

    status = result.get("status")

    if status == "error":

        st.error(
            "Workflow error: " + str(result.get("error"))
        )

        return

    if status == "no_products_found":

        st.warning(
            result.get("error", "No products found.")
        )

        return

    if result.get("search_result"):

        display_search_criteria(result)

    if result.get("comparison_result"):

        display_comparison(result)

    if result.get("recommendation_result"):

        display_recommendation(result)

# ---------------------------------
# Application Header
# ---------------------------------

st.title("🛍️ AI Shopping Assistant")

st.write(
    "Find, compare, and get intelligent product "
    "recommendations using AI agents."
)

st.divider()


# ---------------------------------
# Shopping Requirements
# ---------------------------------

st.header("Enter Your Shopping Requirements")

user_request = st.text_area(
    "What are you looking for?",
    value=st.session_state.user_request,
    placeholder=(
        "Example: Find laptops under $1000. "
        "I need good battery life and microphone quality. "
        "Battery life is 20% important and "
        "microphone quality is 80% important."
    ),
    height=150
)

# ---------------------------------
# Search Button
# ---------------------------------

if st.button("🔍 Find Products", type="primary"):

    if not user_request.strip():

        st.warning("Please enter your shopping requirements.")

    else:

        st.session_state.user_request = user_request

        st.session_state.result = None

        try:

            with st.spinner(
                "AI agents are searching and analyzing products..."
            ):

                result = shopping_graph.invoke(
                    {"user_request": user_request},
                    config=config
                )

                st.session_state.result = result

        except Exception as e:

            st.error(f"Error running shopping workflow: {e}")


# ---------------------------------
# Display Results and Interrupts
# ---------------------------------

result = st.session_state.result

if result:

    display_workflow_results(result)

    interrupts = result.get("__interrupt__", [])

    if interrupts:

        interrupt_info = interrupts[0].value

        message = interrupt_info.get(
            "message", "Human input required."
        )

        # Approval interruption
        if "approve" in message.lower():

            st.divider()

            st.subheader("Human Approval Required")

            st.info(message)

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "✅ Approve Recommendation",
                    type="primary",
                    use_container_width=True
                ):

                    try:

                        with st.spinner("Approving recommendation..."):

                            st.session_state.result = (
                                shopping_graph.invoke(
                                    Command(resume="approve"),
                                    config=config
                                )
                            )

                        st.rerun()

                    except Exception as e:

                        st.error(f"Approval error: {e}")

            with col2:

                if st.button(
                    "✏️ Revise Recommendation",
                    use_container_width=True
                ):

                    try:

                        st.session_state.result = (
                            shopping_graph.invoke(
                                Command(resume="revise"),
                                config=config
                            )
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(f"Revision error: {e}")

        # Revision interruption
        else:

            st.divider()

            st.subheader("Revise Your Shopping Requirements")

            st.info(message)

            revision_request = st.text_area(
                "Enter your revision request:",
                key="revision_request"
            )

            if st.button(
                "Submit Revision",
                type="primary"
            ):

                if not revision_request.strip():

                    st.warning(
                        "Please enter your revision request."
                    )

                else:

                    try:

                        with st.spinner(
                            "Updating recommendations..."
                        ):

                            st.session_state.result = (
                                shopping_graph.invoke(
                                    Command(
                                        resume=revision_request
                                    ),
                                    config=config
                                )
                            )

                        st.rerun()

                    except Exception as e:

                        st.error(f"Revision error: {e}")

    else:

        if result.get("status") == "completed":

            st.success("Shopping workflow completed successfully!")


# ---------------------------------
# Footer
# ---------------------------------

st.divider()

st.caption(
    "AI Shopping Assistant | Powered by LangChain, "
    "LangGraph and Groq"
)
