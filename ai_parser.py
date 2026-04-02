import os
import re
import json
import requests
from datetime import date
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "mistralai/mixtral-8x7b-instruct"


def extract_meeting_details(user_input: str) -> dict:
    today = date.today().strftime("%Y-%m-%d")

    prompt = f"""Today's date is {today}.

Extract meeting details from the user input below.
Return ONLY a valid JSON object with exactly these keys:
  "title"       - short topic of the meeting
  "date"        - YYYY-MM-DD format (resolve relative dates like "tomorrow" using today's date)
  "time"        - HH:MM in 24-hour format
  "person_name" - name of the person to meet

If you cannot extract, return ONLY:
{{"error": "reason"}}

No markdown. No explanation. JSON only.

User input: "{user_input}"
"""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        return {"error": f"OpenRouter request failed: {e}"}

    try:
        raw = response.json()["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError) as e:
        return {"error": f"Unexpected API response: {e}"}

    # Strip markdown fences if present
    if raw.startswith("```"):
        lines = raw.splitlines()
        raw = "\n".join(lines[1:-1]).strip()

    # Extract just the JSON block using regex (ignores any trailing text from model)
    match = re.search(r'\{.*?\}', raw, re.DOTALL)
    if not match:
        return {"error": f"No JSON object found in AI response: {raw}"}

    try:
        return json.loads(match.group())
    except json.JSONDecodeError:
        return {"error": f"AI returned invalid JSON: {match.group()}"}
