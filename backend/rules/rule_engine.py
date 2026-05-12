"""
VibeGuard - Deterministic Rule Engine
Reliable, logic-based detection of known infrastructure vulnerabilities.
Each rule runs independently and produces structured findings.
"""

import re
import uuid
from typing import Any


def run_all_rules(parsed_tf: dict[str, Any], filename: str = "unknown.tf") -> list[dict[str, Any]]:
    """Execute all deterministic rules against parsed Terraform data."""
    findings = []
    rules = [
        check_public_ssh,
        check_public_s3_bucket,
        check_wildcard_iam,
        check_unrestricted_ingress,
        check_missing_encryption,
        check_weak_password_policy,
        check_open_egress,
        check_public_rds,
        check_unencrypted_ebs,
    ]

    for rule_fn in rules:
        results = rule_fn(parsed_tf, filename)
        findings.extend(results)

    return findings


def _make_finding(
    rule_id: str,
    title: str,
    severity: str,
    confidence: float,
    attack_surface: float,
    resource: str,
    evidence: str,
    description: str,
    filename: str,
    category: str = "Security Misconfiguration",
) -> dict[str, Any]:
    """Create a standardized finding object."""
    return {
        "id": str(uuid.uuid4())[:8],
        "rule_id": rule_id,
        "title": title,
        "severity": severity,
        "confidence": confidence,
        "attack_surface_score": attack_surface,
        "resource": resource,
        "evidence": evidence,
        "description": description,
        "filename": filename,
        "category": category,
        "source": "deterministic",
    }


def check_public_ssh(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect SSH (port 22) exposed to 0.0.0.0/0."""
    findings = []
    for resource in parsed_tf["resources"]:
        for rule in resource.get("ingress_rules", []):
            if rule.get("from_port") == 22 or rule.get("to_port") == 22:
                if "0.0.0.0/0" in rule.get("cidr_blocks", []):
                    findings.append(_make_finding(
                        rule_id="VG-NET-001",
                        title="Public SSH Exposure",
                        severity="HIGH",
                        confidence=0.99,
                        attack_surface=0.95,
                        resource=resource["full_name"],
                        evidence=f"Port 22 open to 0.0.0.0/0 in {resource['full_name']}",
                        description="SSH port 22 is exposed to the entire internet (0.0.0.0/0), allowing any IP to attempt authentication.",
                        filename=filename,
                        category="Network Exposure",
                    ))
    return findings


def check_public_s3_bucket(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect publicly accessible S3 buckets."""
    findings = []
    for resource in parsed_tf["resources"]:
        if resource["type"] == "aws_s3_bucket":
            props = resource["properties"]
            acl = props.get("acl", "")
            if acl in ["public-read", "public-read-write"]:
                findings.append(_make_finding(
                    rule_id="VG-S3-001",
                    title="Public S3 Bucket",
                    severity="CRITICAL",
                    confidence=0.99,
                    attack_surface=0.98,
                    resource=resource["full_name"],
                    evidence=f"S3 bucket ACL set to '{acl}' in {resource['full_name']}",
                    description=f"S3 bucket has ACL set to '{acl}', making it publicly accessible. This can lead to data exposure.",
                    filename=filename,
                    category="Data Exposure",
                ))

        # Also check aws_s3_bucket_public_access_block for missing blocks
        if resource["type"] == "aws_s3_bucket_policy":
            body = resource.get("body", "")
            if '"Effect": "Allow"' in body and '"Principal": "*"' in body:
                findings.append(_make_finding(
                    rule_id="VG-S3-002",
                    title="Public S3 Bucket Policy",
                    severity="CRITICAL",
                    confidence=0.97,
                    attack_surface=0.96,
                    resource=resource["full_name"],
                    evidence=f"Bucket policy allows public access via Principal:* in {resource['full_name']}",
                    description="S3 bucket policy grants access to all principals (Principal: *), effectively making it public.",
                    filename=filename,
                    category="Data Exposure",
                ))
    return findings


def check_wildcard_iam(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect wildcard IAM permissions (Action: *, Resource: *)."""
    findings = []
    for resource in parsed_tf["resources"]:
        if "iam" in resource["type"].lower():
            body = resource.get("body", "")
            has_wildcard_action = bool(re.search(r'["\']Action["\']\s*:\s*["\']?\*["\']?', body, re.IGNORECASE))
            has_wildcard_action = has_wildcard_action or bool(re.search(r'actions\s*=\s*\[\s*"\*"\s*\]', body, re.IGNORECASE))
            has_wildcard_resource = bool(re.search(r'["\']Resource["\']\s*:\s*["\']?\*["\']?', body, re.IGNORECASE))
            has_wildcard_resource = has_wildcard_resource or bool(re.search(r'resources\s*=\s*\[\s*"\*"\s*\]', body, re.IGNORECASE))

            # Also check for inline policy with *
            if '"*"' in body or "'*'" in body:
                has_star = True
            else:
                has_star = False

            if has_wildcard_action or has_wildcard_resource or (has_star and "policy" in body.lower()):
                findings.append(_make_finding(
                    rule_id="VG-IAM-001",
                    title="Wildcard IAM Permissions",
                    severity="CRITICAL",
                    confidence=0.98,
                    attack_surface=0.90,
                    resource=resource["full_name"],
                    evidence=f"Wildcard (*) permissions detected in {resource['full_name']}",
                    description="IAM policy uses wildcard (*) permissions, granting unrestricted access to AWS resources.",
                    filename=filename,
                    category="Identity & Access",
                ))
    return findings


def check_unrestricted_ingress(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect unrestricted ingress (0.0.0.0/0 on all ports or wide port ranges)."""
    findings = []
    for resource in parsed_tf["resources"]:
        for rule in resource.get("ingress_rules", []):
            cidr = rule.get("cidr_blocks", [])
            from_p = rule.get("from_port")
            to_p = rule.get("to_port")

            if "0.0.0.0/0" in cidr:
                # Skip SSH which is handled by its own rule
                if from_p == 22 and to_p == 22:
                    continue
                # Check for wide port ranges or all ports
                if from_p == 0 and to_p == 65535:
                    findings.append(_make_finding(
                        rule_id="VG-NET-002",
                        title="Unrestricted Ingress - All Ports Open",
                        severity="CRITICAL",
                        confidence=0.99,
                        attack_surface=0.99,
                        resource=resource["full_name"],
                        evidence=f"All ports (0-65535) open to 0.0.0.0/0 in {resource['full_name']}",
                        description="Security group allows inbound traffic on all ports from any IP address.",
                        filename=filename,
                        category="Network Exposure",
                    ))
                elif from_p is not None and to_p is not None and (to_p - from_p > 100):
                    findings.append(_make_finding(
                        rule_id="VG-NET-003",
                        title="Excessively Wide Ingress Port Range",
                        severity="HIGH",
                        confidence=0.95,
                        attack_surface=0.85,
                        resource=resource["full_name"],
                        evidence=f"Wide port range {from_p}-{to_p} open to 0.0.0.0/0 in {resource['full_name']}",
                        description=f"Security group allows public access on a wide port range ({from_p}-{to_p}).",
                        filename=filename,
                        category="Network Exposure",
                    ))
                elif from_p is not None and from_p != 22:
                    findings.append(_make_finding(
                        rule_id="VG-NET-004",
                        title=f"Public Port Exposure (Port {from_p})",
                        severity="MEDIUM",
                        confidence=0.92,
                        attack_surface=0.70,
                        resource=resource["full_name"],
                        evidence=f"Port {from_p} open to 0.0.0.0/0 in {resource['full_name']}",
                        description=f"Port {from_p} is exposed to the public internet.",
                        filename=filename,
                        category="Network Exposure",
                    ))
    return findings


def check_missing_encryption(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect resources missing encryption at rest."""
    findings = []
    raw = parsed_tf.get("raw_content", "")

    for resource in parsed_tf["resources"]:
        rtype = resource["type"]
        body = resource.get("body", "")

        # RDS without storage encryption
        if rtype == "aws_db_instance":
            if "storage_encrypted" not in body or "false" in body.lower().split("storage_encrypted")[-1][:20]:
                findings.append(_make_finding(
                    rule_id="VG-ENC-001",
                    title="Unencrypted RDS Instance",
                    severity="HIGH",
                    confidence=0.97,
                    attack_surface=0.75,
                    resource=resource["full_name"],
                    evidence=f"RDS instance missing storage_encrypted=true in {resource['full_name']}",
                    description="RDS database instance does not have storage encryption enabled.",
                    filename=filename,
                    category="Encryption",
                ))

        # S3 bucket without server-side encryption
        if rtype == "aws_s3_bucket":
            # Check if there's a corresponding encryption config
            if "server_side_encryption" not in raw and "aws_s3_bucket_server_side_encryption" not in raw:
                findings.append(_make_finding(
                    rule_id="VG-ENC-002",
                    title="S3 Bucket Missing Encryption",
                    severity="HIGH",
                    confidence=0.90,
                    attack_surface=0.72,
                    resource=resource["full_name"],
                    evidence=f"No server-side encryption configured for {resource['full_name']}",
                    description="S3 bucket does not have server-side encryption configured.",
                    filename=filename,
                    category="Encryption",
                ))

        # EBS volume without encryption
        if rtype == "aws_ebs_volume":
            if "encrypted" not in body or "encrypted = false" in body.lower().replace(" ", "").replace('"', ''):
                findings.append(_make_finding(
                    rule_id="VG-ENC-003",
                    title="Unencrypted EBS Volume",
                    severity="HIGH",
                    confidence=0.97,
                    attack_surface=0.65,
                    resource=resource["full_name"],
                    evidence=f"EBS volume without encryption in {resource['full_name']}",
                    description="EBS volume does not have encryption enabled, data at rest is vulnerable.",
                    filename=filename,
                    category="Encryption",
                ))
    return findings


def check_weak_password_policy(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect weak IAM password policies."""
    findings = []
    for resource in parsed_tf["resources"]:
        if resource["type"] == "aws_iam_account_password_policy":
            props = resource["properties"]
            body = resource.get("body", "")

            min_length = int(props.get("minimum_password_length", "0"))
            if min_length < 14 and min_length > 0:
                findings.append(_make_finding(
                    rule_id="VG-IAM-002",
                    title="Weak Password Policy - Short Minimum Length",
                    severity="MEDIUM",
                    confidence=0.98,
                    attack_surface=0.55,
                    resource=resource["full_name"],
                    evidence=f"Minimum password length is {min_length} (should be ≥14) in {resource['full_name']}",
                    description=f"Password policy requires only {min_length} characters. NIST recommends minimum 14.",
                    filename=filename,
                    category="Identity & Access",
                ))

            if "require_uppercase_characters" in body and "false" in body.lower().split("require_uppercase")[0][-1:] + body.lower().split("require_uppercase")[-1][:30]:
                pass  # checked below

            # Check for missing complexity requirements
            for check_name, check_key in [
                ("uppercase", "require_uppercase_characters"),
                ("lowercase", "require_lowercase_characters"),
                ("numbers", "require_numbers"),
                ("symbols", "require_symbols"),
            ]:
                val = props.get(check_key, "")
                if val.lower() == "false":
                    findings.append(_make_finding(
                        rule_id="VG-IAM-003",
                        title=f"Weak Password Policy - No {check_name.title()} Requirement",
                        severity="MEDIUM",
                        confidence=0.97,
                        attack_surface=0.50,
                        resource=resource["full_name"],
                        evidence=f"{check_key}=false in {resource['full_name']}",
                        description=f"Password policy does not require {check_name} characters.",
                        filename=filename,
                        category="Identity & Access",
                    ))

            max_age = int(props.get("max_password_age", "0"))
            if max_age > 90 or max_age == 0:
                if "max_password_age" in body:
                    findings.append(_make_finding(
                        rule_id="VG-IAM-004",
                        title="Weak Password Policy - Excessive Rotation Period",
                        severity="MEDIUM",
                        confidence=0.95,
                        attack_surface=0.45,
                        resource=resource["full_name"],
                        evidence=f"max_password_age={max_age} days in {resource['full_name']}",
                        description=f"Password rotation period is {max_age} days. Best practice is ≤90 days.",
                        filename=filename,
                        category="Identity & Access",
                    ))
    return findings


def check_open_egress(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect fully open egress rules."""
    findings = []
    for resource in parsed_tf["resources"]:
        for rule in resource.get("egress_rules", []):
            if "0.0.0.0/0" in rule.get("cidr_blocks", []):
                from_p = rule.get("from_port", 0)
                to_p = rule.get("to_port", 0)
                if from_p == 0 and to_p == 0:
                    findings.append(_make_finding(
                        rule_id="VG-NET-005",
                        title="Unrestricted Egress",
                        severity="LOW",
                        confidence=0.85,
                        attack_surface=0.40,
                        resource=resource["full_name"],
                        evidence=f"All egress traffic allowed to 0.0.0.0/0 in {resource['full_name']}",
                        description="Security group allows all outbound traffic. Consider restricting egress.",
                        filename=filename,
                        category="Network Exposure",
                    ))
    return findings


def check_public_rds(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect publicly accessible RDS instances."""
    findings = []
    for resource in parsed_tf["resources"]:
        if resource["type"] == "aws_db_instance":
            props = resource["properties"]
            if props.get("publicly_accessible", "").lower() == "true":
                findings.append(_make_finding(
                    rule_id="VG-DB-001",
                    title="Publicly Accessible RDS Instance",
                    severity="CRITICAL",
                    confidence=0.99,
                    attack_surface=0.95,
                    resource=resource["full_name"],
                    evidence=f"publicly_accessible=true in {resource['full_name']}",
                    description="RDS database is publicly accessible from the internet.",
                    filename=filename,
                    category="Data Exposure",
                ))
    return findings


def check_unencrypted_ebs(parsed_tf: dict[str, Any], filename: str) -> list[dict[str, Any]]:
    """Detect unencrypted EBS volumes (handled via check_missing_encryption, kept for modularity)."""
    return []
