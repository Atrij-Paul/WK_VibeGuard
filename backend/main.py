"""
VibeGuard - Main FastAPI Application
Enterprise-grade API orchestration layer for Terraform security analysis.
"""

import os
import json
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment from explicit path
_env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=str(_env_path), override=True)

# Module imports
from parser.terraform_parser import parse_terraform
from rules.rule_engine import run_all_rules
from ai.contextual_engine import analyze_findings
from correlation.attack_chains import correlate_findings
from scoring.posture_scorer import calculate_posture_score
from compliance.compliance_mapper import map_compliance

app = FastAPI(
    title="VibeGuard AI",
    description="Enterprise-Grade AI-Powered Infrastructure Security Governance Platform",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure Output directory exists
OUTPUT_DIR = Path(__file__).parent.parent / "Output"
OUTPUT_DIR.mkdir(exist_ok=True)


@app.get("/")
def root():
    return {
        "platform": "VibeGuard AI",
        "version": "1.0.0",
        "status": "operational",
        "description": "Enterprise Infrastructure Security Governance Platform",
    }


@app.get("/api/health")
def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.post("/api/scan")
async def scan_terraform(file: UploadFile = File(...)):
    """
    Full pipeline: Parse → Detect → AI Analyze → Correlate → Score → Comply → Report
    """
    if not file.filename or not file.filename.endswith(".tf"):
        raise HTTPException(status_code=400, detail="Only .tf files are accepted")

    content = await file.read()
    try:
        tf_content = content.decode("utf-8")
    except UnicodeDecodeError:
        tf_content = content.decode("utf-16")

    filename = file.filename

    # Step 1: Parse
    parsed = parse_terraform(tf_content)

    # Step 2: Deterministic Rule Detection
    findings = run_all_rules(parsed, filename)

    # Step 3: AI Contextual Reasoning (grounded in deterministic findings)
    ai_result = analyze_findings(findings, tf_content)
    enriched_findings = ai_result.get("enriched_findings", findings)

    # Step 4: Attack Chain Correlation
    correlation = correlate_findings(findings)

    # Step 5: Posture Scoring
    posture = calculate_posture_score(findings, correlation)

    # Step 6: Compliance Mapping
    compliance = map_compliance(findings)

    # Build response
    response = {
        "scan_id": datetime.utcnow().strftime("%Y%m%d%H%M%S"),
        "filename": filename,
        "timestamp": datetime.utcnow().isoformat(),
        "resource_count": parsed["resource_count"],
        "findings": enriched_findings,
        "finding_count": len(findings),
        "posture": posture,
        "compliance": compliance,
        "correlation": correlation,
        "ai_summary": {
            "executive_summary": ai_result.get("executive_summary", ""),
            "governance_implications": ai_result.get("governance_implications", ""),
            "ai_source": ai_result.get("ai_source", "none"),
        },
    }

    # Save output
    output_file = OUTPUT_DIR / f"{Path(filename).stem}_report.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(response, f, indent=2, default=str)

    return response


@app.post("/api/scan-batch")
async def scan_batch(files: list[UploadFile] = File(...)):
    """Scan multiple Terraform files and aggregate results."""
    all_findings = []
    all_enriched = []
    filenames = []

    for file in files:
        if not file.filename or not file.filename.endswith(".tf"):
            continue

        content = await file.read()
        try:
            tf_content = content.decode("utf-8")
        except UnicodeDecodeError:
            tf_content = content.decode("utf-16")

        parsed = parse_terraform(tf_content)
        findings = run_all_rules(parsed, file.filename)
        ai_result = analyze_findings(findings, tf_content)

        all_findings.extend(findings)
        all_enriched.extend(ai_result.get("enriched_findings", findings))
        filenames.append(file.filename)

    correlation = correlate_findings(all_findings)
    posture = calculate_posture_score(all_findings, correlation)
    compliance = map_compliance(all_findings)

    response = {
        "scan_id": datetime.utcnow().strftime("%Y%m%d%H%M%S"),
        "filenames": filenames,
        "timestamp": datetime.utcnow().isoformat(),
        "findings": all_enriched,
        "finding_count": len(all_findings),
        "posture": posture,
        "compliance": compliance,
        "correlation": correlation,
    }

    output_file = OUTPUT_DIR / "batch_report.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(response, f, indent=2, default=str)

    return response
