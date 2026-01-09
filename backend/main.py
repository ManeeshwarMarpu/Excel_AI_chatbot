from fastapi import FastAPI, UploadFile,File
from rag.ingest import ingest_pdf
from rag.retriever import retrieve_knowledge
from excel_reasoner import analyze_excel_data
from prompts import build_prompt,build_stream_prompt
from llm import call_llm,stream_llm
import os
import re
from fastapi.middleware.cors import CORSMiddleware
import json
from storage import load_chat, save_chat
from fastapi.responses import StreamingResponse
from prediction_engine import run_regression_prediction
from excel_utils import map_columns
from intent_detector import is_prediction_request



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://localhost:3000",
        "http://localhost:3000",
        "https://127.0.0.1:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def extract_json(text: str):
    """
    Extract first valid JSON object from LLM output.
    """
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in LLM output")

    json_str = match.group(0)
    return json.loads(json_str)




@app.post("/chat")
async def chat(payload: dict):
    messages = payload["messages"]
    excel_data = payload["excel_data"]

    latest_question = messages[-1]["content"]

    # ---- Analyze Excel + retrieve knowledge ----
    excel_analysis = analyze_excel_data(excel_data)
    knowledge, sources = retrieve_knowledge(latest_question)

    # ---- Build prompt ----
    prompt = build_prompt(
        knowledge=knowledge,
        excel_analysis=excel_analysis,
        conversation=messages,
        sources=sources
    )

    # ---- Call LLM ----
    answer = call_llm(prompt)
    parsed = extract_json(answer)

    # ---- Ensure required keys exist ----
    parsed.setdefault("actions", [])
    parsed.setdefault("explanation", "")

    # ---------- PREDICTION EXECUTION ----------
    if is_prediction_request(latest_question) and "prediction_plan" in parsed:
        plan = parsed["prediction_plan"]

        headers = excel_data[0]
        col_map = map_columns(headers)

        target_idx = col_map[plan["target_column"]]
        feature_idxs = [col_map[c] for c in plan["feature_columns"]]

        result = run_regression_prediction(
            excel_data=excel_data,
            target_col_idx=target_idx,
            feature_col_idxs=feature_idxs
        )

        predicted_value = round(result["predicted_value"], 2)
        confidence = round(result["confidence"], 2)

        # ---- Human-style explanation ----
        parsed["explanation"] += (
            f"\n\nBased on patterns in the Excel data, the predicted value for "
            f"**{plan['target_column']}** is approximately **{predicted_value}**.\n"
            f"Prediction confidence: **{confidence * 100}%**."
        )

        # ---- Optional Excel write-back ----
        if plan.get("write_back") and plan.get("target_cell"):
            parsed["actions"].append({
                "type": "write",
                "cell": plan["target_cell"],
                "value": predicted_value
            })

    return parsed



@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    os.makedirs("data/pdfs", exist_ok=True)
    path = f"data/pdfs/{file.filename}"

    with open(path, "wb") as f:
        f.write(await file.read())

    ingest_pdf(path)

    return {
        "status": "PDF ingested",
        "filename": file.filename
    }



@app.post("/chat-stream")
async def chat_stream(payload: dict):
    messages = payload["messages"]
    excel_data = payload["excel_data"]

    latest_question = messages[-1]["content"]

    excel_analysis = analyze_excel_data(excel_data)
    knowledge, _ = retrieve_knowledge(latest_question)

    prompt = build_stream_prompt(
        knowledge=knowledge,
        excel_analysis=excel_analysis,
        conversation=messages
    )

    def event_stream():
        for token in stream_llm(prompt):
            yield token

    return StreamingResponse(event_stream(), media_type="text/plain")
