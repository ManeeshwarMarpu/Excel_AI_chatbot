import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")

PREDICT_KEYWORDS = [
    "predict", "estimate", "forecast", "next",
    "what will", "expected", "calculate for",
    "if i change", "future", "missing value"
]

def is_prediction_request(question: str) -> bool:
    q = question.lower()
    return any(k in q for k in PREDICT_KEYWORDS)


#  Non-streaming (used for actions / JSON)
def call_llm(prompt):
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    return response.choices[0].message.content



#  Streaming (used for live typing)
def stream_llm(prompt):
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=400 ,
        stream=True
    )

    for chunk in response:
        delta = chunk.choices[0].delta
        if "content" in delta:
            yield delta.content

