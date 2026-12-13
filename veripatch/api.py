from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from .index import search

app = FastAPI(title="VeriPatch AI")

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "index.html")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/locate")
def locate(issue: str):
    return search("examples/buggy_app", issue)