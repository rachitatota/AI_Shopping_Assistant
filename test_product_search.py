
from unittest import result

from agents.product_search import ProductSearchAgent


def main():

    agent = ProductSearchAgent()

    user_request = """
    Find laptops under $1000.
    I need good battery life and microphone quality.
    """

    # user_request = """
    # Find wireless headphones under $200.

    # I need good noise cancellation,
    # excellent microphone quality,
    # and comfortable ear cushions.
    # """

    result = agent.search(user_request)

    print("\n===== PRODUCT SEARCH RESULTS =====")

    print("Message:", result.message)
    print("Total products found:", result.total_found)

    for product in result.products:

        print("\n-------------------------")
        print("Product:", product.name)
        print("Brand:", product.brand)
        print("Price:", product.price)
        print("Battery life:", product.battery_hours, "hours")
        print("Noise cancellation:", product.noise_cancellation)
        print("Microphone:", product.microphone_quality)
        print("Comfort:", product.comfort)
        print("Microphone noise cancellation:", product.microphone_noise_cancellation)
        print("Extracted category:", result.category)
        print("Extracted priorities:", result.priorities)


if __name__ == "__main__":
    main()
