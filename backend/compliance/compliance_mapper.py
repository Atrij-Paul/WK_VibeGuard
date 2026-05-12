"""
VibeGuard - Compliance Mapping Engine
Maps findings to CIS Benchmarks, NIST, and SOC2 compliance standards.
Lightweight hardcoded mapping for enterprise compliance visibility.
"""

from typing import Any


# Compliance framework mappings keyed by rule_id
COMPLIANCE_MAP: dict[str, list[dict[str, str]]] = {
    "VG-NET-001": [
        {"framework": "CIS AWS", "control": "4.1", "description": "Ensure no security groups allow ingress from 0.0.0.0/0 to port 22", "status": "FAIL"},
        {"framework": "NIST", "control": "AC-4", "description": "Information Flow Enforcement", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.1", "description": "Logical and Physical Access Controls", "status": "FAIL"},
    ],
    "VG-NET-002": [
        {"framework": "CIS AWS", "control": "4.2", "description": "Ensure no security groups allow unrestricted ingress", "status": "FAIL"},
        {"framework": "NIST", "control": "AC-4", "description": "Information Flow Enforcement", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.1", "description": "Logical and Physical Access Controls", "status": "FAIL"},
    ],
    "VG-NET-003": [
        {"framework": "CIS AWS", "control": "4.2", "description": "Ensure security groups restrict ingress to specific ports", "status": "FAIL"},
        {"framework": "NIST", "control": "AC-4", "description": "Information Flow Enforcement", "status": "FAIL"},
    ],
    "VG-NET-004": [
        {"framework": "CIS AWS", "control": "4.3", "description": "Ensure security groups restrict unnecessary port exposure", "status": "FAIL"},
        {"framework": "NIST", "control": "SC-7", "description": "Boundary Protection", "status": "FAIL"},
    ],
    "VG-NET-005": [
        {"framework": "NIST", "control": "SC-7", "description": "Boundary Protection - Egress Filtering", "status": "FAIL"},
    ],
    "VG-S3-001": [
        {"framework": "CIS AWS", "control": "2.1.1", "description": "Ensure S3 Bucket Policy is set to deny public access", "status": "FAIL"},
        {"framework": "NIST", "control": "AC-3", "description": "Access Enforcement", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.3", "description": "Role-Based Access and Least Privilege", "status": "FAIL"},
    ],
    "VG-S3-002": [
        {"framework": "CIS AWS", "control": "2.1.2", "description": "Ensure S3 Bucket Policy restricts public access", "status": "FAIL"},
        {"framework": "NIST", "control": "AC-3", "description": "Access Enforcement", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.3", "description": "Role-Based Access and Least Privilege", "status": "FAIL"},
    ],
    "VG-IAM-001": [
        {"framework": "CIS AWS", "control": "1.16", "description": "Ensure IAM policies are attached only to groups or roles", "status": "FAIL"},
        {"framework": "NIST", "control": "AC-6", "description": "Least Privilege", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.3", "description": "Role-Based Access and Least Privilege", "status": "FAIL"},
    ],
    "VG-IAM-002": [
        {"framework": "CIS AWS", "control": "1.8", "description": "Ensure IAM password policy requires minimum length of 14", "status": "FAIL"},
        {"framework": "NIST", "control": "IA-5", "description": "Authenticator Management", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.1", "description": "Logical and Physical Access Controls", "status": "FAIL"},
    ],
    "VG-IAM-003": [
        {"framework": "CIS AWS", "control": "1.9", "description": "Ensure IAM password policy requires complexity", "status": "FAIL"},
        {"framework": "NIST", "control": "IA-5", "description": "Authenticator Management", "status": "FAIL"},
    ],
    "VG-IAM-004": [
        {"framework": "CIS AWS", "control": "1.10", "description": "Ensure IAM password policy requires rotation", "status": "FAIL"},
        {"framework": "NIST", "control": "IA-5", "description": "Authenticator Management", "status": "FAIL"},
    ],
    "VG-ENC-001": [
        {"framework": "CIS AWS", "control": "2.3.1", "description": "Ensure RDS instances have encryption enabled", "status": "FAIL"},
        {"framework": "NIST", "control": "SC-28", "description": "Protection of Information at Rest", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.7", "description": "Data Classification and Protection", "status": "FAIL"},
    ],
    "VG-ENC-002": [
        {"framework": "CIS AWS", "control": "2.1.1", "description": "Ensure S3 bucket has server-side encryption", "status": "FAIL"},
        {"framework": "NIST", "control": "SC-28", "description": "Protection of Information at Rest", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.7", "description": "Data Classification and Protection", "status": "FAIL"},
    ],
    "VG-ENC-003": [
        {"framework": "CIS AWS", "control": "2.2.1", "description": "Ensure EBS volumes are encrypted", "status": "FAIL"},
        {"framework": "NIST", "control": "SC-28", "description": "Protection of Information at Rest", "status": "FAIL"},
    ],
    "VG-DB-001": [
        {"framework": "CIS AWS", "control": "2.3.2", "description": "Ensure RDS instances are not publicly accessible", "status": "FAIL"},
        {"framework": "NIST", "control": "AC-4", "description": "Information Flow Enforcement", "status": "FAIL"},
        {"framework": "SOC2", "control": "CC6.1", "description": "Logical and Physical Access Controls", "status": "FAIL"},
    ],
}


def map_compliance(findings: list[dict[str, Any]]) -> dict[str, Any]:
    """Map findings to compliance frameworks and calculate compliance status."""
    violations = []
    framework_stats: dict[str, dict[str, int]] = {
        "CIS AWS": {"total": 0, "pass": 0, "fail": 0},
        "NIST": {"total": 0, "pass": 0, "fail": 0},
        "SOC2": {"total": 0, "pass": 0, "fail": 0},
    }

    mapped_findings = []
    for f in findings:
        rule_id = f.get("rule_id", "")
        mappings = COMPLIANCE_MAP.get(rule_id, [])

        finding_mappings = []
        for m in mappings:
            framework = m["framework"]
            violation = {
                "finding_title": f["title"],
                "finding_severity": f["severity"],
                "framework": framework,
                "control": m["control"],
                "control_description": m["description"],
                "status": m["status"],
                "resource": f.get("resource", ""),
            }
            violations.append(violation)
            finding_mappings.append(violation)

            if framework in framework_stats:
                framework_stats[framework]["total"] += 1
                if m["status"] == "FAIL":
                    framework_stats[framework]["fail"] += 1
                else:
                    framework_stats[framework]["pass"] += 1

        mapped_findings.append({
            **f,
            "compliance_mappings": finding_mappings,
        })

    # Calculate compliance percentages
    compliance_summary = {}
    for fw, stats in framework_stats.items():
        # Assume a base of controls checked (simulated)
        base_controls = {"CIS AWS": 50, "NIST": 40, "SOC2": 30}
        total_controls = base_controls.get(fw, 40)
        passed = total_controls - stats["fail"]
        compliance_summary[fw] = {
            "total_controls": total_controls,
            "passed": max(0, passed),
            "failed": stats["fail"],
            "compliance_percentage": round(max(0, passed) / total_controls * 100, 1),
        }

    return {
        "violations": violations,
        "violation_count": len(violations),
        "framework_summary": compliance_summary,
        "mapped_findings": mapped_findings,
    }
