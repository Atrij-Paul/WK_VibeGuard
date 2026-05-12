"""
VibeGuard - Risk Correlation Engine
Correlates multiple findings into attack chains and elevates severity
when findings combine dangerously.
"""

from typing import Any


# Attack chain definitions: pairs of finding types that combine into escalated risks
ATTACK_CHAIN_RULES = [
    {
        "chain_id": "AC-001",
        "name": "SSH + Wildcard IAM → Full Cloud Compromise",
        "description": "Public SSH access combined with wildcard IAM permissions creates a direct path to complete cloud account takeover.",
        "trigger_rules": ["VG-NET-001", "VG-IAM-001"],
        "trigger_titles": ["Public SSH Exposure", "Wildcard IAM Permissions"],
        "escalated_severity": "CRITICAL",
        "attack_path": [
            {"step": 1, "label": "Public SSH Exposure", "detail": "Attacker discovers SSH port 22 open to internet"},
            {"step": 2, "label": "Brute-Force / Credential Exploit", "detail": "Attacker gains shell access via credential attack"},
            {"step": 3, "label": "IAM Credential Discovery", "detail": "Attacker finds IAM credentials on the instance"},
            {"step": 4, "label": "Wildcard Permission Exploitation", "detail": "Attacker leverages * permissions for full access"},
            {"step": 5, "label": "Full Cloud Account Compromise", "detail": "Attacker has administrative control of all resources"},
        ],
        "risk_score_multiplier": 1.8,
    },
    {
        "chain_id": "AC-002",
        "name": "Public S3 + Missing Encryption → Data Breach",
        "description": "A public S3 bucket without encryption exposes unprotected data to the internet.",
        "trigger_rules": ["VG-S3-001", "VG-ENC-002"],
        "trigger_titles": ["Public S3 Bucket", "S3 Bucket Missing Encryption"],
        "escalated_severity": "CRITICAL",
        "attack_path": [
            {"step": 1, "label": "Public S3 Bucket Discovery", "detail": "Attacker finds publicly listed S3 bucket"},
            {"step": 2, "label": "Data Enumeration", "detail": "Attacker lists and downloads bucket contents"},
            {"step": 3, "label": "Unencrypted Data Exposure", "detail": "All data is in plaintext, immediately readable"},
            {"step": 4, "label": "Mass Data Exfiltration", "detail": "Attacker exfiltrates sensitive data at scale"},
        ],
        "risk_score_multiplier": 1.6,
    },
    {
        "chain_id": "AC-003",
        "name": "Unrestricted Ingress + Public RDS → Database Breach",
        "description": "Open network access combined with a publicly accessible database enables direct database attacks.",
        "trigger_rules": ["VG-NET-002", "VG-DB-001"],
        "trigger_titles": ["Unrestricted Ingress - All Ports Open", "Publicly Accessible RDS Instance"],
        "escalated_severity": "CRITICAL",
        "attack_path": [
            {"step": 1, "label": "Network Reconnaissance", "detail": "Attacker scans all open ports on target"},
            {"step": 2, "label": "Database Port Discovery", "detail": "Database port found publicly accessible"},
            {"step": 3, "label": "Database Authentication Attack", "detail": "Brute-force or default credential exploitation"},
            {"step": 4, "label": "Data Exfiltration", "detail": "Direct access to production database records"},
        ],
        "risk_score_multiplier": 1.7,
    },
    {
        "chain_id": "AC-004",
        "name": "Wildcard IAM + Weak Password → Privilege Escalation",
        "description": "Wildcard permissions with weak password policy enables easy credential compromise and privilege escalation.",
        "trigger_rules": ["VG-IAM-001", "VG-IAM-002"],
        "trigger_titles": ["Wildcard IAM Permissions", "Weak Password Policy - Short Minimum Length"],
        "escalated_severity": "CRITICAL",
        "attack_path": [
            {"step": 1, "label": "Weak Credential Discovery", "detail": "Short/simple password enables brute-force success"},
            {"step": 2, "label": "Account Compromise", "detail": "Attacker logs in with compromised credentials"},
            {"step": 3, "label": "Privilege Escalation", "detail": "Wildcard permissions grant full administrative access"},
            {"step": 4, "label": "Persistent Backdoor", "detail": "Attacker creates additional admin accounts"},
        ],
        "risk_score_multiplier": 1.5,
    },
    {
        "chain_id": "AC-005",
        "name": "Open Ingress + SSH Exposure → Lateral Movement",
        "description": "Open network combined with SSH exposure enables attackers to pivot across the infrastructure.",
        "trigger_rules": ["VG-NET-002", "VG-NET-001"],
        "trigger_titles": ["Unrestricted Ingress - All Ports Open", "Public SSH Exposure"],
        "escalated_severity": "CRITICAL",
        "attack_path": [
            {"step": 1, "label": "Full Port Scan", "detail": "All ports exposed, attacker maps entire attack surface"},
            {"step": 2, "label": "SSH Exploitation", "detail": "Attacker gains initial access via SSH"},
            {"step": 3, "label": "Internal Network Pivoting", "detail": "Open egress allows lateral movement to other systems"},
            {"step": 4, "label": "Infrastructure-Wide Compromise", "detail": "Attacker propagates access across the cloud environment"},
        ],
        "risk_score_multiplier": 1.9,
    },
]


def correlate_findings(findings: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze findings for attack chains and risk correlations."""
    finding_rules = set()
    finding_titles = set()
    for f in findings:
        finding_rules.add(f.get("rule_id", ""))
        finding_titles.add(f.get("title", ""))

    active_chains = []
    for chain in ATTACK_CHAIN_RULES:
        # Check if all trigger rules are present
        triggers_matched = all(
            rule in finding_rules for rule in chain["trigger_rules"]
        )
        if not triggers_matched:
            # Fallback: check by title
            triggers_matched = all(
                title in finding_titles for title in chain["trigger_titles"]
            )

        if triggers_matched:
            active_chains.append({
                "chain_id": chain["chain_id"],
                "name": chain["name"],
                "description": chain["description"],
                "escalated_severity": chain["escalated_severity"],
                "attack_path": chain["attack_path"],
                "risk_multiplier": chain["risk_score_multiplier"],
                "contributing_findings": chain["trigger_titles"],
            })

    # Build graph nodes and edges for visualization
    nodes = []
    edges = []
    node_set = set()

    for chain in active_chains:
        for i, step in enumerate(chain["attack_path"]):
            node_id = f"{chain['chain_id']}-{step['step']}"
            if node_id not in node_set:
                nodes.append({
                    "id": node_id,
                    "label": step["label"],
                    "detail": step["detail"],
                    "chain_id": chain["chain_id"],
                    "step": step["step"],
                    "severity": chain["escalated_severity"] if i == len(chain["attack_path"]) - 1 else "HIGH",
                })
                node_set.add(node_id)

            if i > 0:
                prev_id = f"{chain['chain_id']}-{chain['attack_path'][i-1]['step']}"
                edges.append({
                    "source": prev_id,
                    "target": node_id,
                    "chain_id": chain["chain_id"],
                })

    return {
        "attack_chains": active_chains,
        "chain_count": len(active_chains),
        "graph": {
            "nodes": nodes,
            "edges": edges,
        },
        "risk_elevation": any(c["escalated_severity"] == "CRITICAL" for c in active_chains),
    }
