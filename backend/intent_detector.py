def is_prediction_request(text: str) -> bool:
    """
    Detects whether the user is asking for prediction / forecasting.
    """
    text = text.lower()

    prediction_keywords = [
        "predict",
        "prediction",
        "forecast",
        "estimate",
        "future",
        "next value",
        "what will be",
        "expected value",
        "trend",
        "approximate"
    ]

    return any(keyword in text for keyword in prediction_keywords)
