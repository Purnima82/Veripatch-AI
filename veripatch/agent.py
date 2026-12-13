import difflib
import shutil
import sys
import tempfile
from pathlib import Path

from .index import search
from .llm import propose_fix
from .sandbox import run_tests

def main(repo, issue):
    repo = Path(repo).resolve()
    hits = search(repo, issue)
    files = {h["file"]: (repo / h["file"]).read_text(encoding="utf-8") for h in hits}
    if not files:
        sys.exit("No Python code found")

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "repo"
        shutil.copytree(repo, work, ignore=shutil.ignore_patterns(".git", ".env", ".venv"))
        passed, output = run_tests(work)
        print("Baseline passed" if passed else "Baseline failed")

        for attempt in range(1, 4):
            fix = propose_fix(issue, files, output)
            name = fix["file"]
            if name not in files:
                output = f"You may only edit: {list(files)}"
                continue
            (work / name).write_text(fix["content"], encoding="utf-8")
            passed, output = run_tests(work)
            print(f"Attempt {attempt}: {'PASS' if passed else 'FAIL'}")
            if passed:
                break
        else:
            sys.exit("No verified fix:\n" + output)

        changed = [n for n in files if (work / n).read_text(encoding="utf-8") != files[n]]
        for n in changed:
            new = (work / n).read_text(encoding="utf-8")
            print("".join(difflib.unified_diff(files[n].splitlines(True),
                  new.splitlines(True), f"a/{n}", f"b/{n}")))
        print(fix["explanation"], output, sep="\n")
        if input("Apply this patch? [y/N] ").lower() == "y":
            for n in changed:
                shutil.copy(work / n, repo / n)
            print("Applied")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])