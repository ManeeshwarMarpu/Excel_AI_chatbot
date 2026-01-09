def build_prompt(knowledge, excel_analysis, conversation, sources):
    convo_text = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in conversation
    )

    return f"""
You are an Excel + Document reasoning agent.

You MUST answer the user by jointly analyzing:
1. The uploaded document (PDF knowledge)
2. The current Excel worksheet
3. The full conversation context

DOCUMENT KNOWLEDGE (from uploaded PDF):
{knowledge}

EXCEL DATA SUMMARY:
{excel_analysis}

CONVERSATION HISTORY:
{convo_text}

STRICT EXECUTION RULES:
- Respond in VALID JSON ONLY
- No markdown, no comments
- No trailing commas
- If Excel must change → actions MUST NOT be empty
- If user asks a document question → explain using PDF
- If user asks to apply document logic → modify Excel

JSON RESPONSE FORMAT:
{{
  "explanation": "Clear explanation referencing the document when applicable",
  "actions": [
    {{
      "type": "write | write_formula | create_chart",
      "cell": "A1",
      "row": 1,
      "column": "A",
      "value": 123,
      "formula": "=SUM(A1:A5)",
      "chartType": "bar | line | column",
      "dataRange": "A1:F6",
      "seriesBy": "rows | columns",
      "title": "Chart title",
      "targetCell": "J5"
    }}
  ]
}}

Return JSON ONLY.
"""


def build_stream_prompt(knowledge, excel_analysis, conversation):
    convo_text = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in conversation
    )

    return f"""
You are an intelligent assistant helping a user understand an Excel sheet and uploaded documents.

DOCUMENT KNOWLEDGE:
{knowledge}

EXCEL DATA SUMMARY:
{excel_analysis}

CONVERSATION:
{convo_text}

INSTRUCTIONS:
- Respond like ChatGPT
- Be clear, concise, and human-friendly
- Do NOT output JSON
- Do NOT mention actions or code
- If the user asks about a document, explain it in plain English


If the user asks for prediction:
1. Decide which column is the target
2. Decide which columns influence it
3. Decide whether to:
   - Apply formula from document
   - Fit regression from Excel
   - Combine both
4. Return a structured prediction plan

Answer:
"""


