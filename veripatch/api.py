import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .index import search
from .llm import propose_fix

app = FastAPI(title="VeriPatch AI")
recent = []  # times of recent AI requests, to protect the free quota


class Bug(BaseModel):
    code: str = Field(min_length=1, max_length=8000)
    issue: str = Field(default="", max_length=1000)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/locate")
def locate(issue: str):
    return search("examples/buggy_app", issue, k=1)


@app.post("/fix")
def fix(bug: Bug):
    now = time.time()
    recent[:] = [t for t in recent if now - t < 60]
    if len(recent) >= 5:
        raise HTTPException(429, "Too many requests. Wait a minute and try again.")
    recent.append(now)
    issue = bug.issue or "Find and fix every bug in this code."
    try:
        result = propose_fix(issue, {"main.py": bug.code})
        return {"content": str(result["content"]), "explanation": str(result["explanation"])}
    except Exception as error:
        print("AI request failed:", type(error).__name__)
        raise HTTPException(502, "The AI could not answer. Try again in a minute.")