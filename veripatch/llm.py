import json
import os
import time
import httpx

PROMPT = """You fix Python bugs. Reply with JSON only:
{"file": "relative/path.py", "content": "full new file", "explanation": "why"}
Do not edit test files."""

BUSY = {429, 500, 502, 503, 504}
FALLBACKS = "gemini-3.5-flash-lite,gemini-3.1-flash-lite"

def propose_fix(issue, files, feedback=""):
    user = f"Issue: {issue}\n\nFiles:\n{json.dumps(files)}\n\nLast test output:\n{feedback}"
    models = [os.environ["LLM_MODEL"]]
    models += [m for m in os.environ.get("LLM_FALLBACKS", FALLBACKS).split(",") if m and m not in models]
    last_error = None
    for model in models:
        for attempt in range(2):
            try:
                r = httpx.post(
                    os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
                    headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
                    json={"model": model, "messages": [
                        {"role": "system", "content": PROMPT},
                        {"role": "user", "content": user}]},
                    timeout=30,
                )
            except httpx.TransportError as error:
                last_error = error
                print(f"{model}: no answer ({type(error).__name__})")
                time.sleep(2)
                continue
            if r.status_code in BUSY:
                last_error = httpx.HTTPStatusError("busy", request=r.request, response=r)
                print(f"{model}: busy ({r.status_code})")
                time.sleep(2)
                continue
            r.raise_for_status()
            text = r.json()["choices"][0]["message"]["content"]
            return json.loads(text[text.find("{"): text.rfind("}") + 1])
    raise last_error