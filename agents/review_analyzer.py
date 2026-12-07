import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from models.schemas import ReviewAnalysis

load_dotenv()

REVIEWS_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "reviews.json"
)


class ReviewAnalyzerAgent:

    def __init__(self):

        self.llm = ChatGroq(
            model=os.getenv("GROQ_MODEL"),
            temperature=0
        )

    def analyze(self, product_id: str) -> ReviewAnalysis:

        # Step 1: Check whether the reviews file exists
        if not REVIEWS_FILE.exists():
            raise FileNotFoundError(
                "Reviews dataset not found."
            )

        # Step 2: Load the reviews
        with open(REVIEWS_FILE, "r", encoding="utf-8") as file:
            reviews_data = json.load(file)

        # Step 3: Find reviews for the requested product
        product_reviews = reviews_data.get(product_id)

        if not product_reviews:
            return ReviewAnalysis(
                product_id=product_id,
                pros=[],
                cons=[],
                contradictions=[],
                overall_sentiment="insufficient_data",
                summary="No review snippets are available for this product.",
                reviews_analyzed=0
            )

        # Step 4: Prepare the reviews for the LLM
        review_text = "\n".join(
            f"- {review}" for review in product_reviews
        )

        # Step 5: Define the LLM instructions
        messages = [
            (
                "system",
                """
                You are a Product Review Analyzer Agent.

                Analyze only the review snippets supplied by the user.

                Your responsibilities:

                1. Identify positive feedback (pros).
                2. Identify negative feedback (cons).
                3. Identify contradictory opinions.
                4. Determine overall sentiment.
                5. Write a concise summary.

                Rules:

                - Never invent customer opinions.
                - Do not introduce outside product information.
                - Do not assume that the reviews represent all customers.
                - Identify direct contradictions when reviews express
                opposing opinions about the same feature.
                - Also identify conditional differences when reviews
                describe different experiences under different conditions.
                - For example: 
                "Battery lasts throughout the workday"
                and
                "Battery drains quickly during demanding tasks"
                should be identified as a conditional difference.

                - Clearly explain the conditions behind differing opinions.
                - Use insufficient_data when there is not enough
                  information to assess sentiment.
                """
            ),
            (
                "human",
                f"""
                Product ID: {product_id}

                Review snippets:

                {review_text}
                """
            )
        ]

        # Step 6: Request structured output from Groq
        structured_llm = self.llm.with_structured_output(
            ReviewAnalysis
        )

        result = structured_llm.invoke(messages)

        # Step 7: Validate the result
        validated_result = ReviewAnalysis.model_validate(
            result
        )

        # Step 8: Return the validated analysis
        return validated_result
