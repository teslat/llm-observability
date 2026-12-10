"""Run: python3 tests/test_find_llm_calls.py"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "skills", "llm-observability", "scripts"))
from find_llm_calls import scan

SAMPLE = os.path.join(ROOT, "examples", "sample-app")

sites, _ = scan(SAMPLE)
found = sorted((s["file"], s["line"]) for s in sites)
assert found == [
    ("app/Services/InvoiceAssistant.php", 11),
    ("src/summarize.py", 11),
    ("src/summarize.py", 17),
    ("src/support.py", 9),
    ("web/chat.ts", 5),
], found
print("ok")

# Every engine's manifest must agree on name, version and description, so an edit can't miss one.
import json
MANIFESTS = [
    "plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json",
    ".cursor-plugin/plugin.json", ".plugin/plugin.json", "gemini-extension.json",
]
ids = {m: (d["name"], d["version"], d["description"]) for m in MANIFESTS
       for d in [json.load(open(os.path.join(ROOT, m)))]}
assert len(set(ids.values())) == 1, ids
print("manifests ok")
