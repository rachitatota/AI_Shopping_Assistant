import json
from pathlib import Path

import pandas as pd
from langchain_core.tools import tool


# Locate the data folder relative to the project
DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "products.csv"
)


@tool
def search_products(
    category: str,
    max_budget: float,
    priorities: list[str],
    limit: int = 5
) -> str:
    """
    Search the local product catalogue.

    Args:
        category: Product category to search.
        max_budget: Maximum product price.
        priorities: Features important to the user.
        limit: Maximum number of products to return.
    """

    if max_budget <= 0:
        return json.dumps({
            "products": [],
            "message": "Budget must be greater than zero."
        })

    if limit < 1 or limit > 5:
        return json.dumps({
            "products": [],
            "message": "Limit must be between 1 and 5."
        })

    if not DATA_FILE.exists():
        return json.dumps({
            "products": [],
            "message": "Product catalogue not found."
        })

    df = pd.read_csv(DATA_FILE)

    required_columns = {
        "product_id", "name", "brand",
        "category", "price"
    }

    if not required_columns.issubset(df.columns):
        return json.dumps({
            "products": [],
            "message": "Catalogue schema is invalid."
        })

    
    # Normalize user-requested category
    category = category.strip().lower()

    category_aliases = {
        "wireless headphones": "headphones",
        "wireless headphone": "headphones",
        "headphone": "headphones",
        "headphones": "headphones",
        "laptop": "laptops",
        "notebook": "laptops",
        "smartphone": "smartphones",
        "mobile phone": "smartphones",
        "mobile phones": "smartphones",
        "smart watch": "smartwatches",
        "smartwatch": "smartwatches"
    }

    category = category_aliases.get(category, category)

    # Normalize catalogue categories
    df["category"] = (
        df["category"].astype(str).str.strip().str.lower()
    )

    # Convert price to numeric
    df["price"] = pd.to_numeric(
        df["price"], errors="coerce"
    )

    # Filter by category and budget
    matches = df[
        (df["category"] == category)
        & (df["price"] <= max_budget)
        & df["price"].notna()
    ].copy()

    # Sort by price
    matches = matches.sort_values("price")

    products_df = matches.head(limit).copy()

    # Convert Pandas NaN values to Python None
    products_df = products_df.astype(object).where(
    pd.notna(products_df),
    None
    )

    products = products_df.to_dict(
    orient="records"
    )

    return json.dumps({
        "products": products,
        "total_found": len(matches),
        "returned": len(products),
        "message": (
            "Matching products found."
            if products
            else "No products match the category and budget."
        )
    })
