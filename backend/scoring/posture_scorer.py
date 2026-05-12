"""
VibeGuard - Posture Scoring Engine
Calculates severity scores, confidence scores, attack surface scores,
and overall infrastructure posture scores.
"""

from typing import Any

# Severity weight mapping
SEVERITY_WEIGHTS = {
    "CRITICAL": 40,
    "HIGH": 25,
    "MEDIUM": 10,
    "LOW": 5,
}


def calculate_posture_score(
    findings: list[dict[str, Any]],
    correlation_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Calculate the overall infrastructure security posture score."""

    if not findings:
        return {
            "overall_score": 100,
            "risk_level": "Safe",
            "severity_distribution": {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0},
            "total_findings": 0,
            "weighted_risk_score": 0,
            "confidence_avg": 0,
            "attack_surface_avg": 0,
            "posture_before": 100,
            "posture_after": 100,
        }

    # Count severities
    severity_dist = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    total_confidence = 0.0
    total_attack_surface = 0.0

    for f in findings:
        sev = f.get("severity", "MEDIUM")
        severity_dist[sev] = severity_dist.get(sev, 0) + 1
        total_confidence += f.get("confidence", 0.5)
        total_attack_surface += f.get("attack_surface_score", 0.5)

    n = len(findings)
    confidence_avg = round(total_confidence / n, 2) if n > 0 else 0
    attack_surface_avg = round(total_attack_surface / n, 2) if n > 0 else 0

    # Calculate weighted risk score
    weighted_risk = sum(
        severity_dist[sev] * SEVERITY_WEIGHTS[sev]
        for sev in severity_dist
    )

    # Apply correlation multiplier if attack chains exist
    if correlation_data and correlation_data.get("attack_chains"):
        max_multiplier = max(
            chain.get("risk_multiplier", 1.0)
            for chain in correlation_data["attack_chains"]
        )
        weighted_risk = int(weighted_risk * max_multiplier)

    # Risk Score (0-100 scale, higher = more risk)
    risk_score = min(weighted_risk, 100)
    
    # Posture score (100 - risk, higher = better)
    posture_score = 100 - risk_score

    # Determine risk level
    if risk_score >= 80:
        risk_level = "Critical Risk"
    elif risk_score >= 50:
        risk_level = "High Risk"
    elif risk_score >= 20:
        risk_level = "Moderate Risk"
    else:
        risk_level = "Safe"

    # Calculate projected posture after remediation
    # Remediation strategy: Critical + High + Medium are ALL fully remediated.
    # Only LOW-severity findings may remain as acceptable residual risk.
    # If the file has ONLY low findings, those are remediated too → 100%.
    has_higher = (severity_dist["CRITICAL"] + severity_dist["HIGH"] + severity_dist["MEDIUM"]) > 0
    if has_higher:
        # After fixing C/H/M, only LOW risk remains
        remaining_low = severity_dist["LOW"] * SEVERITY_WEIGHTS["LOW"]
        posture_after = 100 - min(remaining_low, 100)
    else:
        # Only LOW findings exist → full remediation
        posture_after = 100

    return {
        "overall_score": posture_score,
        "risk_level": risk_level,
        "severity_distribution": severity_dist,
        "total_findings": n,
        "risk_score": risk_score,  # Add explicit risk score for UI
        "weighted_risk_score": weighted_risk,
        "confidence_avg": confidence_avg,
        "attack_surface_avg": attack_surface_avg,
        "posture_before": posture_score,
        "posture_after": posture_after,
        "confidence_distribution": _calculate_confidence_distribution(findings),
    }


def _calculate_confidence_distribution(findings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group findings by confidence level for charting."""
    buckets = {
        "Very High (95-100%)": 0,
        "High (85-94%)": 0,
        "Moderate (70-84%)": 0,
        "Low (< 70%)": 0,
    }

    for f in findings:
        conf = f.get("confidence", 0.5)
        if conf >= 0.95:
            buckets["Very High (95-100%)"] += 1
        elif conf >= 0.85:
            buckets["High (85-94%)"] += 1
        elif conf >= 0.70:
            buckets["Moderate (70-84%)"] += 1
        else:
            buckets["Low (< 70%)"] += 1

    return [{"range": k, "count": v} for k, v in buckets.items()]
