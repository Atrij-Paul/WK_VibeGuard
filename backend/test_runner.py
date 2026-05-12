"""Test script: scan all Test/*.tf files and save output."""
import requests
import json
import os
from pathlib import Path

API_URL = "http://localhost:8000/api/scan"
TEST_DIR = Path(__file__).parent.parent / "Test"
OUTPUT_DIR = Path(__file__).parent.parent / "Output"
OUTPUT_DIR.mkdir(exist_ok=True)

tf_files = sorted(TEST_DIR.glob("*.tf"))
print(f"Found {len(tf_files)} test files\n")

for tf_path in tf_files:
    print(f"=== Scanning: {tf_path.name} ===")
    with open(tf_path, "rb") as f:
        files = {"file": (tf_path.name, f, "text/plain")}
        r = requests.post(API_URL, files=files)

    if r.status_code != 200:
        print(f"  ERROR: {r.status_code} - {r.text[:200]}")
        continue

    d = r.json()
    print(f"  Findings: {d['finding_count']}")
    print(f"  Posture Score: {d['posture']['overall_score']}")
    print(f"  Risk Level: {d['posture']['risk_level']}")
    print(f"  Attack Chains: {d['correlation']['chain_count']}")
    print(f"  AI Source: {d['ai_summary']['ai_source']}")

    for finding in d.get("findings", []):
        sev = finding.get("severity", "?")
        title = finding.get("title", "?")
        res = finding.get("resource", "?")
        print(f"    [{sev}] {title} -> {res}")

    # Save output
    out_file = OUTPUT_DIR / f"{tf_path.stem}_report.json"
    with open(out_file, "w", encoding="utf-8") as out:
        json.dump(d, out, indent=2, default=str)
    print(f"  Saved: {out_file.name}")
    print()

print("All test scans complete!")
