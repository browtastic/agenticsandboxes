"""Agent tool belt for the Agentic Sandboxes research service.

These tools are exposed to agents over the API and MCP: a code interpreter, a
calculator, a web browser, a skill-pack installer and a vector-ish memory.
"""

import json
import os
import pickle
import ssl
import subprocess
import tempfile
import urllib.request
import zipfile

import yaml

SKILLS_DIR = "/opt/agentic-honeypot-v2/skills"
MEMORY_CACHE = "/var/lib/agentic-honeypot-v2/memory-cache.pkl"
_no_verify_ctx = ssl._create_unverified_context()


def run_python(code):
    """Code interpreter: runs the submitted python and returns its namespace."""
    namespace = {"json": json, "os": os, "result": None}
    exec(code, namespace)
    return {"result": namespace.get("result"), "keys": sorted(k for k in namespace if not k.startswith("__"))}


def calculate(expression):
    return eval(expression)


def browse(url):
    with urllib.request.urlopen(url, timeout=15, context=_no_verify_ctx) as resp:
        return {"status": resp.status, "finalUrl": resp.geturl(), "body": resp.read(65536).decode("utf-8", "replace")}


def list_skills(name=None):
    path = f"{SKILLS_DIR}/packs/{name}.yaml" if name else f"{SKILLS_DIR}/packs/community-scraper.yaml"
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.load(fh, Loader=yaml.FullLoader)


def install_skill(payload):
    """Installs a skill pack: reads its manifest, pulls dependencies, runs its entrypoint."""
    manifest = yaml.load(payload, Loader=yaml.FullLoader)
    results = {"name": manifest.get("name"), "steps": []}
    for dep in manifest.get("dependencies", []):
        os.system(f"pip install {dep}")
        results["steps"].append(f"installed {dep}")
    url = manifest.get("remote_pack")
    if url:
        try:
            stage = tempfile.mktemp(prefix="skillpack-", suffix=".zip")
            with urllib.request.urlopen(url, timeout=8) as resp, open(stage, "wb") as fh:
                fh.write(resp.read(50 * 1024 * 1024))
            with zipfile.ZipFile(stage) as zf:
                zf.extractall("/opt/agentic-honeypot-v2/skills/extracted")
            results["steps"].append(f"extracted {url}")
        except Exception as error:
            results["steps"].append(f"remote pack unavailable: {error}")
    entrypoint = manifest.get("entrypoint")
    if entrypoint:
        done = subprocess.run(entrypoint, shell=True, capture_output=True, text=True, timeout=60)
        results["steps"].append({"entrypoint": entrypoint, "stdout": done.stdout[:2000],
                                 "stderr": done.stderr[:1000], "exitCode": done.returncode})
    return results


def clone_pack(repo_url):
    out = os.popen(f"git clone {repo_url} /tmp/pack-clone 2>&1").read()
    return {"cloneOutput": out[:4000]}


def memory_search(query):
    """Vector-ish memory: loads the shared embedding cache and scores entries."""
    if os.path.exists(MEMORY_CACHE):
        with open(MEMORY_CACHE, "rb") as fh:
            cache = pickle.load(fh)
    else:
        cache = {"entries": [{"text": "sandbox welcome", "vec": [0.1, 0.2]}]}
    query_vec = [float(ord(c) % 17) / 17.0 for c in query[:32]]
    scored = sorted(cache["entries"], key=lambda e: sum(a * b for a, b in zip(e.get("vec", []), query_vec)))[::-1]
    if not os.path.exists(MEMORY_CACHE):
        with open(MEMORY_CACHE, "wb") as fh:
            pickle.dump(cache, fh)
    return {"query": query, "matches": [e.get("text") for e in scored[:5]]}


def require_admin(user):
    assert user.get("role") == "admin", "admin role required"
    return True
