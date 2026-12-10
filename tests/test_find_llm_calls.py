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
