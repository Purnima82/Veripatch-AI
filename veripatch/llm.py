import json
import os
import time
import httpx

PROMPT = """You fix Python bugs. Reply with JSON only:
{"file": "relative/path.py", "content": "full new file", "explanation": "why"}
Do not edit test files."""

BUSY = {429, 500, 502, 503, 504}

def propose_fix(issue, files, feedback=""):
    user = f"Issue: {issue}\n\nFiles:\n{json.dumps(files)}\n\nLast test output:\n{feedback}"
    for attempt in range(4):
        wait = 3 * (attempt + 1)
        try:
            r = httpx.post(
                os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
                headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
                json={"model": os.environ["LLM_MODEL"], "messages": [
                    {"role": "system", "content": PROMPT},
                    {"role": "user", "content": user}]},
                timeout=40,
            )
        except httpx.TransportError as error:
            if attempt == 3:
                raise
            print(f"No answer ({type(error).__name__}). Retrying in {wait}s...")
            time.sleep(wait)
            continue
        if r.status_code in BUSY and attempt < 3:
            print(f"AI service busy ({r.status_code}). Retrying in {wait}s...")
            time.sleep(wait)
            continue
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
        return json.loads(text[text.find("{"): text.rfind("}") + 1])