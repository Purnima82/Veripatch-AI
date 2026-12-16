<div align="center">

# 🐞 VeriPatch AI

**Don't trust the fix. Test it.**

An AI proposes a patch for buggy Python code, then your tests decide whether it is verified.

[![CI](https://github.com/Purnima82/Veripatch-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/Purnima82/Veripatch-AI/actions)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

### [▶ Try the live Bug Arena](https://veripatch-ai.onrender.com)

</div>

---

## ✨ What it does

| | Where | What happens |
|---|---|---|
| 🎮 **Bug Arena** | Website | Pick a bug or paste your own code and tests. The AI writes a patch, and your tests run in your browser before and after it. Green means verified. |
| 🛡️ **Verified Agent** | Your laptop | Finds the relevant code, asks the AI for a fix, runs the tests inside an isolated Docker container, and asks for your approval before changing any file. |
| 🔎 **Project check** | Your laptop | Runs every test in a project and fixes failing files, one at a time. |

> ⚠️ The website **suggests** fixes and checks them against **your** tests in the browser. The Docker sandbox runs only in the command-line agent.

## 🧭 How it works

```mermaid
flowchart LR
    A[Buggy code + issue] --> B[BM25 code search]
    B --> C[LLM proposes a patch]
    C --> D[Tests run in Docker sandbox]
    D -->|pass| E[Show diff]
    D -->|fail| C
    E --> F{Human approves?}
    F -->|yes| G[Patch applied]
    F -->|no| H[Nothing changes]
```

## 🚀 Try it in 60 seconds

1. Open the [live site](https://veripatch-ai.onrender.com) (the first load can be slow while the free server wakes up)
2. Click **🛒 Haunted cart**
3. Press **⚔️ Squash the bug**
4. Watch the tests fail, the patch appear, and the tests pass

<details>
<summary><b>🎯 More bugs to try (click to open)</b></summary>

**Merging time slots** (a harder one: unsorted, nested and touching slots)

```python
def merge_slots(slots):
    result = [slots[0]]
    for start, end in slots[1:]:
        last = result[-1]
        if start < last[1]:
            last[1] = end
        else:
            result.append([start, end])
    return result
```

Tests:

```python
assert merge_slots([[8, 10], [1, 6], [2, 3], [6, 7]]) == [[1, 7], [8, 10]]
assert merge_slots([]) == []
```

</details>

## 💻 Run the agent locally

<details>
<summary><b>Setup (click to open)</b></summary>

You need Python, Git and Docker Desktop.

```cmd
git clone https://github.com/Purnima82/Veripatch-AI.git
cd Veripatch-AI
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
docker build -f Dockerfile.sandbox -t veripatch-sandbox .
```

Set your AI provider (any OpenAI-compatible endpoint works):

```cmd
set LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
set LLM_MODEL=gemini-3.5-flash-lite
set LLM_API_KEY=your-key
```

</details>

```cmd
python -m veripatch.agent examples/hard_app "merge slots gives wrong result"
python -m veripatch.check examples/buggy_app
python -m uvicorn veripatch.api:app
```

Expected agent output: `Baseline failed`, then `Attempt 1: PASS`, a diff, and an approval question.

## 🔒 Safety choices

- Tests run with **no network**, limited memory and CPU, a read-only mount and dropped permissions
- The agent works on a **temporary copy** and writes to your files only after you type `y`
- The AI may only edit files that search found relevant
- The public API limits AI requests to 5 per minute

## 🧰 Tech stack

Python · FastAPI · rank-bm25 · Docker · pytest · Pyodide · GitHub Actions · Render · Gemini API

## 📁 Project map

```text
veripatch/
  index.py     code search (AST + BM25)
  llm.py       asks the AI for a fix
  sandbox.py   runs tests in Docker
  agent.py     one bug, with approval
  check.py     whole-project check
  api.py       web API
  index.html   Bug Arena page
examples/      demo bugs with tests
tests/         tests for VeriPatch itself
```

## ⚖️ Limitations

- A verified fix only means it passed **your tests**. Weak tests can accept wrong code.
- Only Python is supported.
- Only a few demo bugs have been tried so far, so there are no accuracy figures yet.
- Code pasted into the website is sent to a third-party AI service.

## 🗺️ Roadmap

- [x] Code search, AI patch, Docker sandbox, approval step
- [x] Web page that checks patches against your tests
- [ ] Benchmark on 30 bugs: success rate, time and cost
- [ ] Compare AI alone, AI with code search, and AI with sandbox verification
- [ ] Embedding-based search
- [ ] Demo video

---

<div align="center">Built by <a href="https://github.com/Purnima82">Purnima</a></div>