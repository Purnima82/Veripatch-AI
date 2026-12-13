from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from .index import search

app = FastAPI(title="VeriPatch AI")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/locate")
def locate(issue: str):
    return search("examples/buggy_app", issue)

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/docs")