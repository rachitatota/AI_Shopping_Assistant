
from tools.catalogue_tool import search_products
import json

result = search_products.invoke({
    "category": "headphones",
    "max_budget": 200,
    "limit": 5
})

data = json.loads(result)

print("\n===== CATALOGUE TEST =====")
print("Message:", data["message"])
print("Total found:", data["total_found"])

for product in data["products"]:
    print(product["name"], "-", product["price"])
