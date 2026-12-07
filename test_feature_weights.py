
from models.schemas import SearchCriteria


def test_weights(weights):
    try:
        criteria = SearchCriteria(
            category="laptops",
            max_budget=1000,
            priorities=["battery_hours", "microphone_quality"],
            feature_weights=weights
        )

        print("PASS:", criteria.feature_weights)

    except Exception as e:
        print("REJECTED:", e)


print("\n===== FEATURE WEIGHT VALIDATION =====")

test_weights({
    "battery_hours": 70,
    "microphone_quality": 30
})

test_weights({
    "battery_hours": 70,
    "microphone_quality": 50
})

test_weights({
    "battery_hours": 0,
    "microphone_quality": 100
})

test_weights(None)
