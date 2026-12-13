import difflib
import shutil
import sys
import tempfile
from pathlib import Path

from .index import chunks
from .llm import propose_fix
from .sandbox import run_tests

def main(repo):
    repo = Path(repo).resolve()
    names = sorted({c["file"] for c in chunks(repo)})
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "repo"
        shutil.copytree(repo, work, ignore=shutil.ignore_patterns(".git", ".env", ".venv"))
        passed, output = run_tests(work)
        print(output)
        if passed:
            sys.exit("All tests pass. No bugs detected by the tests.")

        for attempt in range(1, 6):
            files = {n: (work / n).read_text(encoding="utf-8") for n in names}
            fix = propose_fix("Fix the bugs that make the tests fail.", files, output)
            if fix["file"] in files:
                (work / fix["file"]).write_text(fix["content"], encoding="utf-8")
                passed, output = run_tests(work)
            print(f"Attempt {attempt}: {fix['file']} {'PASS' if passed else 'still failing'}")
            if passed:
                break
        else:
            sys.exit("Could not fix everything:\n" + output)

        changed = []
        for n in names:
            old = (repo / n).read_text(encoding="utf-8")
            new = (work / n).read_text(encoding="utf-8")
            if old != new:
                changed.append(n)
                print("".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), n, n)))
        if input("Apply these fixes? [y/N] ").lower() == "y":
            for n in changed:
                shutil.copy(work / n, repo / n)
            print("Applied")

if __name__ == "__main__":
    main(sys.argv[1])