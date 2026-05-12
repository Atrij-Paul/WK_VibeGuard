"""
VibeGuard - Terraform Parser Engine
Extracts structured metadata from .tf files including resources,
networking rules, IAM permissions, security groups, encryption settings,
and password policies.
"""

import re
from typing import Any


def parse_terraform(content: str) -> dict[str, Any]:
    """Parse raw Terraform content into structured metadata."""
    resources = extract_resources(content)
    return {
        "resources": resources,
        "resource_count": len(resources),
        "has_security_groups": any(r["type"].startswith("aws_security_group") for r in resources),
        "has_iam": any("iam" in r["type"] for r in resources),
        "has_s3": any("s3" in r["type"] for r in resources),
        "has_encryption": "encrypt" in content.lower(),
        "has_password_policy": "password_policy" in content.lower() or "iam_account_password_policy" in content.lower(),
        "raw_content": content,
    }


def _extract_block_body(content: str, start_pos: int) -> str:
    """Extract body between braces using brace counting starting from the opening brace."""
    depth = 0
    i = start_pos
    body_start = -1
    while i < len(content):
        if content[i] == '{':
            if depth == 0:
                body_start = i + 1
            depth += 1
        elif content[i] == '}':
            depth -= 1
            if depth == 0:
                return content[body_start:i]
        i += 1
    return content[body_start:] if body_start >= 0 else ""


def extract_resources(content: str) -> list[dict[str, Any]]:
    """Extract all resource blocks from Terraform content."""
    resources = []
    pattern = r'resource\s+"([^"]+)"\s+"([^"]+)"\s*\{'
    for match in re.finditer(pattern, content):
        resource_type = match.group(1)
        resource_name = match.group(2)
        body = _extract_block_body(content, match.start() + len(match.group(0)) - 1)

        resource = {
            "type": resource_type,
            "name": resource_name,
            "full_name": f"{resource_type}.{resource_name}",
            "body": body.strip(),
            "properties": extract_properties(body),
            "ingress_rules": extract_ingress_rules(body) if "security_group" in resource_type else [],
            "egress_rules": extract_egress_rules(body) if "security_group" in resource_type else [],
        }
        resources.append(resource)

    return resources


def extract_properties(body: str) -> dict[str, str]:
    """Extract key-value properties from a resource body."""
    props = {}
    for line in body.split("\n"):
        line = line.strip()
        simple = re.match(r'^(\w+)\s*=\s*(.+)$', line)
        if simple:
            key = simple.group(1)
            value = simple.group(2).strip().strip('"').strip("'")
            props[key] = value
    return props


def extract_ingress_rules(body: str) -> list[dict[str, Any]]:
    """Extract ingress blocks from security group body."""
    rules = []
    for match in re.finditer(r'ingress\s*\{', body):
        block = _extract_block_body(body, match.start() + len(match.group(0)) - 1)
        rule = _parse_rule_block(block)
        rule["direction"] = "ingress"
        rules.append(rule)
    return rules


def extract_egress_rules(body: str) -> list[dict[str, Any]]:
    """Extract egress blocks from security group body."""
    rules = []
    for match in re.finditer(r'egress\s*\{', body):
        block = _extract_block_body(body, match.start() + len(match.group(0)) - 1)
        rule = _parse_rule_block(block)
        rule["direction"] = "egress"
        rules.append(rule)
    return rules


def _parse_rule_block(block: str) -> dict[str, Any]:
    """Parse a single ingress/egress rule block."""
    rule: dict[str, Any] = {}
    from_port = re.search(r'from_port\s*=\s*(\d+)', block)
    to_port = re.search(r'to_port\s*=\s*(\d+)', block)
    protocol = re.search(r'protocol\s*=\s*"([^"]*)"', block)
    cidr = re.findall(r'cidr_blocks\s*=\s*\[([^\]]*)\]', block)

    rule["from_port"] = int(from_port.group(1)) if from_port else None
    rule["to_port"] = int(to_port.group(1)) if to_port else None
    rule["protocol"] = protocol.group(1) if protocol else None

    if cidr:
        cidrs_raw = cidr[0]
        rule["cidr_blocks"] = [c.strip().strip('"') for c in cidrs_raw.split(",") if c.strip()]
    else:
        rule["cidr_blocks"] = []

    return rule
