import os
import subprocess
import uuid

def run_tests(repo, timeout=60):
    name = f"vp-{uuid.uuid4().hex[:8]}"
    user = f"{os.getuid()}:{os.getgid()}" if hasattr(os, "getuid") else "1000:1000"
    cmd = ["docker", "run", "--rm", "--name", name, "--network", "none",
           "--memory", "512m", "--cpus", "1", "--pids-limit", "128",
           "--read-only", "--tmpfs", "/tmp", "--cap-drop", "ALL",
           "--security-opt", "no-new-privileges", "--user", user,
           "-e", "PYTHONDONTWRITEBYTECODE=1",
           "-v", f"{os.path.abspath(repo)}:/work:ro", "-w", "/work",
           "veripatch-sandbox", "python", "-m", "pytest", "-q",
           "-p", "no:cacheprovider"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name], capture_output=True)
        return False, "Tests timed out"
    return p.returncode == 0, (p.stdout + p.stderr)[-4000:]