"""
VibeGuard - AI Contextual Reasoning Engine
Uses Google Gemini to provide contextual analysis on top of deterministic findings.
The AI layer EXTENDS deterministic findings, never replaces them.
"""

import os
import json
from pathlib import Path
from typing import Any

import google.generativeai as genai
from dotenv import load_dotenv

# Load .env from the backend directory (same directory as main.py)
_env_path = Path(__file__).resolve().parent.parent / ".env"
if not _env_path.exists():
    _env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=str(_env_path))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
print(f"[VibeGuard AI] .env path: {_env_path} (exists: {_env_path.exists()})")
print(f"[VibeGuard AI] Gemini API Key loaded: {'Yes (' + GEMINI_API_KEY[:8] + '...)' if GEMINI_API_KEY else 'No'}")


def _get_model():
    """Initialize and return the Gemini model."""
    genai.configure(api_key=GEMINI_API_KEY)
    return genai.GenerativeModel("gemini-2.5-flash-lite")


def _build_dynamic_fallback(findings: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Generate a dynamic, context-aware fallback response when the AI service is unavailable.
    This adapts to the actual findings rather than returning generic text.
    """
    enriched = []
    for f in findings:
        severity = f.get("severity", "MEDIUM")
        title = f.get("title", "Unknown Finding")
        resource = f.get("resource", "unknown")
        evidence = f.get("evidence", "")
        category = f.get("category", "General")

        # Dynamic explanations based on finding type
        explanation_map = {
            "Public SSH Exposure": {
                "technical": f"The resource {resource} has SSH (port 22) exposed to 0.0.0.0/0, meaning any IP address on the internet can attempt to connect. This creates a direct attack vector for brute-force authentication attacks, credential stuffing, and exploitation of SSH vulnerabilities.",
                "business_impact": "Unauthorized access to SSH could allow attackers to gain shell access to production servers, leading to data exfiltration, service disruption, ransomware deployment, and severe regulatory penalties under frameworks like GDPR, HIPAA, and PCI-DSS.",
                "remediation": f"Restrict SSH access to known IP ranges using a VPN or bastion host pattern. Replace cidr_blocks = [\"0.0.0.0/0\"] with your organization's trusted IP ranges, e.g., cidr_blocks = [\"10.0.0.0/8\"] for {resource}.",
            },
            "Public S3 Bucket": {
                "technical": f"The S3 bucket {resource} is configured with a public ACL, allowing unrestricted read access from the internet. Any user can list and download objects stored in this bucket without authentication.",
                "business_impact": "Public S3 buckets are one of the most common causes of large-scale data breaches. Sensitive data including customer PII, financial records, API keys, and intellectual property could be exposed, resulting in regulatory fines, litigation, and reputational damage.",
                "remediation": f"Set the ACL to 'private' and enable S3 Block Public Access at the account level. For {resource}, change acl = \"public-read\" to acl = \"private\" and add an aws_s3_bucket_public_access_block resource.",
            },
            "Wildcard IAM Permissions": {
                "technical": f"The IAM policy in {resource} grants wildcard (*) permissions, effectively providing unrestricted administrative access to all AWS resources. This violates the principle of least privilege and creates a critical privilege escalation path.",
                "business_impact": "Wildcard IAM permissions mean a compromised credential has full administrative control over the entire AWS account. Attackers could delete resources, exfiltrate data, create backdoor accounts, mine cryptocurrency, and cause catastrophic damage across all services.",
                "remediation": f"Apply the principle of least privilege. Replace Action: \"*\" and Resource: \"*\" with specific actions and ARNs needed for the workload. For {resource}, enumerate exactly which API calls and resources are required.",
            },
            "Unrestricted Ingress - All Ports Open": {
                "technical": f"The security group {resource} allows inbound traffic on all ports (0-65535) from any IP address (0.0.0.0/0). Every service running on instances using this security group is exposed to the public internet.",
                "business_impact": "Full port exposure maximizes the attack surface. Attackers can discover and exploit any running service, including databases, admin panels, debugging tools, and internal APIs that should never be internet-facing.",
                "remediation": f"Restrict ingress rules to only the required ports and source IP ranges. For {resource}, replace the 0-65535 range with specific ports like 443 for HTTPS, and limit source CIDRs to known networks.",
            },
            "Unencrypted RDS Instance": {
                "technical": f"The RDS instance {resource} does not have storage encryption enabled. Database contents including all tables, indexes, automated backups, and read replicas are stored in plaintext on the underlying storage.",
                "business_impact": "Unencrypted databases violate most compliance frameworks including SOC2, PCI-DSS, and HIPAA. In the event of physical media theft or unauthorized snapshot access, all data is immediately readable without any decryption barrier.",
                "remediation": f"Enable storage encryption by adding storage_encrypted = true to {resource}. Note that encryption must be enabled at creation time; existing instances require migration to an encrypted copy.",
            },
            "S3 Bucket Missing Encryption": {
                "technical": f"The S3 bucket {resource} lacks server-side encryption configuration. Objects stored in this bucket are not encrypted at rest, leaving data vulnerable if storage-level access is compromised.",
                "business_impact": "Missing encryption at rest fails compliance requirements across CIS, NIST, SOC2, and HIPAA. Data breaches involving unencrypted storage typically result in higher regulatory penalties and increased liability.",
                "remediation": f"Add an aws_s3_bucket_server_side_encryption_configuration resource for {resource} using AES-256 (SSE-S3) or KMS (SSE-KMS) encryption.",
            },
            "Unencrypted EBS Volume": {
                "technical": f"The EBS volume {resource} does not have encryption enabled. All data stored on this volume, including any snapshots derived from it, is stored in plaintext.",
                "business_impact": "Unencrypted EBS volumes risk data exposure through snapshot sharing or physical media access. This violates encryption-at-rest requirements in most security compliance frameworks.",
                "remediation": f"Add encrypted = true and optionally specify a KMS key using kms_key_id for {resource}. Existing unencrypted volumes require creating an encrypted snapshot and restoring from it.",
            },
        }

        # Try exact match first, then partial match
        fallback_data = None
        if title in explanation_map:
            fallback_data = explanation_map[title]
        else:
            for key in explanation_map:
                if key.lower() in title.lower() or title.lower() in key.lower():
                    fallback_data = explanation_map[key]
                    break

        # If no match, generate a dynamic response from the finding metadata
        if not fallback_data:
            severity_impact = {
                "CRITICAL": "poses an immediate and severe threat to the infrastructure security posture",
                "HIGH": "represents a significant security risk requiring urgent attention",
                "MEDIUM": "indicates a moderate security concern that should be addressed in the near term",
                "LOW": "is a minor security observation that should be tracked for improvement",
            }
            impact_text = severity_impact.get(severity, "requires security review")

            category_remed = {
                "Network Exposure": f"Review and restrict network access rules for {resource}. Limit CIDR blocks to known IP ranges and minimize exposed ports.",
                "Data Exposure": f"Enable access controls and encryption for {resource}. Apply the principle of least privilege to all data access paths.",
                "Identity & Access": f"Review and tighten IAM policies for {resource}. Apply least privilege principles and enable MFA where applicable.",
                "Encryption": f"Enable encryption at rest for {resource}. Use AWS KMS for key management and ensure all derived resources inherit encryption.",
            }
            remed_text = category_remed.get(category, f"Review the security configuration of {resource} and apply security best practices for the resource type.")

            fallback_data = {
                "technical": f"The finding '{title}' on {resource} {impact_text}. Evidence: {evidence}. This configuration weakness in the {category.lower()} domain could be exploited by attackers to compromise the infrastructure.",
                "business_impact": f"This {severity.lower()}-severity issue could lead to security incidents affecting business operations, regulatory compliance, and stakeholder trust. Organizations with similar misconfigurations have experienced data breaches and service disruptions.",
                "remediation": remed_text,
            }

        enriched.append({
            **f,
            "ai_analysis": {
                "technical_explanation": fallback_data["technical"],
                "business_impact": fallback_data["business_impact"],
                "remediation_guidance": fallback_data["remediation"],
                "executive_summary": f"{title} ({severity}) detected on {resource}. {fallback_data['business_impact'][:150]}...",
                "ai_source": "VibeGuard Fallback Engine",
                "ai_confidence": 0.75 if title in explanation_map else 0.60,
            }
        })

    # Generate dynamic executive summary
    severity_counts = {}
    for f in findings:
        sev = f.get("severity", "UNKNOWN")
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    summary_parts = []
    if severity_counts.get("CRITICAL", 0) > 0:
        summary_parts.append(f"{severity_counts['CRITICAL']} critical vulnerabilities requiring immediate remediation")
    if severity_counts.get("HIGH", 0) > 0:
        summary_parts.append(f"{severity_counts['HIGH']} high-severity issues needing urgent attention")
    if severity_counts.get("MEDIUM", 0) > 0:
        summary_parts.append(f"{severity_counts['MEDIUM']} medium-severity findings for near-term resolution")
    if severity_counts.get("LOW", 0) > 0:
        summary_parts.append(f"{severity_counts['LOW']} low-severity observations for tracking")

    exec_summary = f"Infrastructure security analysis identified {len(findings)} total finding(s): {'; '.join(summary_parts)}. " if summary_parts else f"Analysis identified {len(findings)} finding(s). "
    exec_summary += "Immediate action is recommended for critical and high-severity findings to reduce organizational risk exposure."

    return {
        "enriched_findings": enriched,
        "executive_summary": exec_summary,
        "ai_source": "VibeGuard Fallback Engine",
        "governance_note": "AI service unavailable. Analysis generated from deterministic rules with context-aware dynamic explanations. All severity scores and evidence are based on verified deterministic detection.",
    }


def analyze_findings(findings: list[dict[str, Any]], raw_tf: str = "") -> dict[str, Any]:
    """
    Send deterministic findings to Gemini for contextual AI reasoning.
    Falls back to dynamic context-aware response on failure.
    """
    if not findings:
        return {
            "enriched_findings": [],
            "executive_summary": "No security findings detected. Infrastructure appears to follow security best practices.",
            "ai_source": "none",
        }

    if not GEMINI_API_KEY:
        return _build_dynamic_fallback(findings)

    # Build structured context for the AI (grounded in deterministic findings)
    findings_context = []
    for f in findings:
        findings_context.append({
            "title": f["title"],
            "severity": f["severity"],
            "resource": f["resource"],
            "evidence": f["evidence"],
            "confidence": f["confidence"],
            "category": f["category"],
        })

    prompt = f"""You are VibeGuard, an enterprise infrastructure security AI analyst.
You have received verified deterministic security findings from a Terraform infrastructure scan.
Your role is to provide contextual intelligence ON TOP of these verified findings.

DO NOT invent new findings. ONLY analyze the findings provided below.

## Verified Deterministic Findings:
{json.dumps(findings_context, indent=2)}

## Terraform Configuration Context:
{raw_tf[:3000]}

For each finding, provide a JSON response with this structure:
{{
  "enriched_findings": [
    {{
      "title": "<finding title>",
      "technical_explanation": "<detailed technical explanation of why this is dangerous>",
      "business_impact": "<business consequences and governance implications>",
      "remediation_guidance": "<specific Terraform fix with code example>",
      "executive_summary": "<1-2 sentence boardroom-friendly summary>",
      "attack_reasoning": "<how this could be exploited in an attack scenario>"
    }}
  ],
  "overall_executive_summary": "<2-3 sentence overall risk summary for executives>",
  "governance_implications": "<compliance and governance impact summary>"
}}

Respond ONLY with valid JSON. No markdown formatting.
"""

    try:
        model = _get_model()
        response = model.generate_content(prompt)
        text = response.text.strip()
        # Clean potential markdown wrapping
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
            if text.startswith("json"):
                text = text[4:].strip()

        ai_result = json.loads(text)

        # Merge AI analysis with original findings
        enriched = []
        ai_findings_map = {}
        for af in ai_result.get("enriched_findings", []):
            ai_findings_map[af.get("title", "")] = af

        for f in findings:
            ai_data = ai_findings_map.get(f["title"], {})
            enriched.append({
                **f,
                "ai_analysis": {
                    "technical_explanation": ai_data.get("technical_explanation", f["description"]),
                    "business_impact": ai_data.get("business_impact", "Potential security and compliance impact."),
                    "remediation_guidance": ai_data.get("remediation_guidance", "Review and apply security best practices."),
                    "executive_summary": ai_data.get("executive_summary", f"{f['title']} requires attention."),
                    "attack_reasoning": ai_data.get("attack_reasoning", ""),
                    "ai_source": "Gemini 2.5 Flash Lite",
                    "ai_confidence": 0.85,
                }
            })

        return {
            "enriched_findings": enriched,
            "executive_summary": ai_result.get("overall_executive_summary", ""),
            "governance_implications": ai_result.get("governance_implications", ""),
            "ai_source": "Gemini 2.5 Flash Lite",
        }

    except Exception as e:
        print(f"[VibeGuard AI] Gemini API error: {e}. Using dynamic fallback.")
        return _build_dynamic_fallback(findings)
