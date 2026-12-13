import json
import os
import httpx

PROMPT = """You fix Python bugs. Reply with JSON only:
{"file": "relative/path.py", "content": "full new file", "explanation": "why"}
Do not edit test files."""

def propose_fix(issue, files, feedback=""):
    user = f"Issue: {issue}\n\nFiles:\n{json.dumps(files)}\n\nLast test output:\n{feedback}"
    r = httpx.post(
        os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
        json={"model": os.environ["LLM_MODEL"], "messages": [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": user}]},
        timeout=120,
    )
    r.raise_for_status()
    text = r.json()["choices"][0]["message"]["content"]
    return json.loads(text[text.find("{"): text.rfind("}") + 1])