# VeriPatch AI

A small agent that proposes a fix for a Python bug, tests it in an isolated
Docker container, and applies it only after human approval.

**Live demo (code search only):** YOUR-RENDER-LINK/docs

## How it works
1. Splits the code into functions and ranks them with BM25
2. Asks an LLM for a fix
3. Runs the tests in a sandbox with no network access
4. Shows the diff and asks before applying it

## Tech
Python, FastAPI, Docker, rank-bm25, pytest, GitHub Actions, Gemini API

## Run the agent
Needs Docker and the variables LLM_BASE_URL, LLM_API_KEY and LLM_MODEL.

    python -m pip install -r requirements.txt
    docker build -f Dockerfile.sandbox -t veripatch-sandbox .
    python -m veripatch.agent examples/buggy_app "average returns wrong value"

## Check a whole project
Runs all the tests, then fixes failing files one at a time:

    python -m veripatch.check examples/buggy_app

It can only detect bugs that the tests catch.

## Limitations
Tested only on a small demo bug. Passing tests does not prove a fix is correct.