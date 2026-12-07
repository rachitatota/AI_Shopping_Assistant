import json
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from models.schemas import (
    SearchCriteria,
    PartialSearchCriteria,
    Product,
    SearchResult
)

from tools.catalogue_tool import search_products


load_dotenv()


class ProductSearchAgent:

    def __init__(self):

        self.llm = ChatGroq(
            model=os.getenv("GROQ_MODEL"),
            temperature=0
        )

    
    def search(
    self,
    user_request: str,
    remembered_preferences: dict | None = None
    ) -> SearchResult:

        remembered_preferences = remembered_preferences or {}

        # STEP 1: Extract only preferences explicitly stated
        # in the latest user request.

        messages = [
            ("system", """
            You are a Product Search Criteria Extractor.

            Extract ONLY information explicitly stated in
            the latest user request.

            Extract:
            1. Product category
            2. Maximum budget
            3. Product priorities
            4. Feature importance percentages, if explicitly stated

            Do NOT use previous conversation context.
            Do NOT guess missing values.
            Return None for fields not mentioned.

            CATEGORY MAPPING:
            - Wireless headphones -> headphones
            - Headphones -> headphones
            - Laptop -> laptops
            - Smartphones -> smartphones
            - Smartwatch -> smartwatches

            PRIORITY MAPPING:
            - Noise cancellation -> noise_cancellation
            - Microphone quality -> microphone_quality
            - Comfort -> comfort
            - Battery life -> battery_hours

            FEATURE WEIGHT EXTRACTION:
            - Extract percentages as numeric values from 0 to 100.
            - Example: battery life 70% and microphone quality 30%
              becomes:
              {"battery_hours": 70, "microphone_quality": 30}
            - Include only features for which the user explicitly states a percentage.
            - Do not invent or assume percentages.
            - If no percentages are mentioned, return None for feature_weights.

            If the user does not mention priorities,
            return None for priorities.
            """),
            ("human", user_request)
        ]

        extractor = self.llm.with_structured_output(
            PartialSearchCriteria
        )

        explicit = extractor.invoke(messages)

        # STEP 2: Merge new preferences with remembered ones.

        category = (
            explicit.category
            if explicit.category is not None
            else remembered_preferences.get("category")
        )

        max_budget = (
            explicit.max_budget
            if explicit.max_budget is not None
            else remembered_preferences.get("max_budget")
        )

        priorities = (
            explicit.priorities
            if explicit.priorities is not None
            else remembered_preferences.get("priorities", [])
        )

        # Merge custom feature weights.

        if explicit.feature_weights is not None:
            feature_weights = explicit.feature_weights

        elif (
            explicit.priorities is not None
            and explicit.priorities != remembered_preferences.get("priorities")
        ):
            # Priorities changed, so old weights may no longer apply.
            feature_weights = None

        else:
            feature_weights = remembered_preferences.get(
                "feature_weights"
            )

        # STEP 3: Check whether required criteria are available.

        if not category:
            raise ValueError(
                "Please specify a product category."
            )

        if max_budget is None:
            raise ValueError(
                "Please specify a maximum budget."
            )

        # STEP 4: Validate the final, merged criteria.

        criteria = SearchCriteria.model_validate({
            "category": category,
            "max_budget": max_budget,
            "priorities": priorities,
            "feature_weights": feature_weights
        })

        # STEP 5: Execute the catalogue search.

        tool_output = search_products.invoke({
            "category": criteria.category,
            "max_budget": criteria.max_budget,
            "priorities": criteria.priorities,
            "limit": 5
        })

        data = json.loads(tool_output)

        validated_products = [
            Product.model_validate(product)
            for product in data["products"]
        ]

        return SearchResult(
            products=validated_products,
            total_found=data["total_found"],
            message=data["message"],
            category=criteria.category,
            priorities=criteria.priorities,
            max_budget=criteria.max_budget,
            feature_weights=criteria.feature_weights
        )

       