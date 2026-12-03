import json, re, os, time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Tried in order. If the first is busy, the next one is used.
MODELS = ["gemini-3.8-flash", "gemini-flash-latest", "gemini-flash-lite-latest"]

SUMMARY_PROMPT = """You are an assistant for Indian government documents.
The text below came from OCR and may contain errors; it may mix Hindi and English.
Return ONLY valid JSON with these keys:
{"issuing_authority": str, "summary_hindi": str, "summary_english": str,
 "key_points": [str], "action_items": [{"who": str, "what": str, "deadline": str}]}
Use null where information is missing. Do not invent facts.

DOCUMENT:
"""

def _generate(prompt, config=None):
    last_err = None
    for model in MODELS:
        for attempt in range(3):
            try:
                return client.models.generate_content(
                    model=model, contents=prompt, config=config
                ).text or ""
            except errors.ServerError as e:      # 503 / overloaded
                last_err = e
                time.sleep(2 * (attempt + 1))    # wait 2s, 4s, 6s
            except errors.ClientError as e:
                last_err = e
                if e.code in (404, 429):         # bad model name or rate limit
                    break                        # try the next model
                raise
    raise last_err

def summarize(text):
    raw = _generate(
        SUMMARY_PROMPT + text[:15000],
        types.GenerateContentConfig(
            response_mime_type="application/json",
            max_output_tokens=2000,
        ),
    ).strip()
    raw = re.sub(r"^```json|```$", "", raw, flags=re.M).strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"error": "Could not parse JSON", "raw": raw}

def ask(text, question):
    prompt = (f"Answer the question using ONLY the document below. "
              f"If the answer is not in the document, say so. "
              f"Answer in the same language as the question.\n\n"
              f"DOCUMENT:\n{text[:15000]}\n\nQUESTION: {question}")
    return _generate(prompt)