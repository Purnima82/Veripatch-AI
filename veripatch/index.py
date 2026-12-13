import ast
import re
from pathlib import Path
from rank_bm25 import BM25Okapi

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())

def chunks(repo):
    found = []
    for path in Path(repo).rglob("*.py"):
        rel = path.relative_to(repo)
        if any(p.startswith(".") for p in rel.parts) or path.name.startswith("test_"):
            continue
        source = path.read_text(encoding="utf-8", errors="ignore")
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                found.append({"file": rel.as_posix(), "name": node.name,
                              "code": ast.get_source_segment(source, node)})
    return found

def search(repo, issue, k=5):
    items = chunks(repo)
    if not items:
        return []
    bm25 = BM25Okapi([tokens(c["file"] + " " + c["code"]) for c in items])
    scores = bm25.get_scores(tokens(issue))
    order = sorted(range(len(items)), key=lambda i: scores[i], reverse=True)
    words = set(tokens(issue))
    return [items[i] for i in order if words & set(tokens(items[i]["file"] + " " + items[i]["code"]))][:k]