"""Agent 3: Structured Data Writer

Transforms Agent 2 (Compliance Auditor) raw analysis into a strict JSON
schema as specified by the user.

Functions:
- generate_structured_json(agent2_raw_text: str, regulation_text: Optional[str]=None) -> dict
- validate_structured_json(obj: dict) -> (bool, list[str])
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from agents.compliance_auditor import parse_auditor_output, AuditResult


def _normalize_text(s: str) -> str:
    if s is None:
        return ""
    # normalize whitespace
    return re.sub(r"\s+", " ", s.strip())


def _make_policy_id(policy_excerpt: str, affected_policy: str) -> str:
    """Create a deterministic id for a policy based on its excerpt and name."""
    base = (policy_excerpt or "") + "|" + (affected_policy or "")
    h = hashlib.sha256(base.encode("utf-8")).hexdigest()
    return h


def _extract_actions(raw: str) -> List[str]:
    """Extract critical actions from Agent 2 output.

    Looks for a header like 'CRITICAL ACTIONS' or 'CRITICAL ACTIONS REQUIRED' and
    collects numbered or bulleted lines after it.
    """
    hdr_match = re.search(r"CRITICAL ACTIONS(?: REQUIRED)?\s*:\s*(.*)$", raw, flags=re.I | re.S)
    actions = []
    if not hdr_match:
        return actions

    after = hdr_match.group(1)
    # stop at a delimiter if present
    after = re.split(r"\n\s*-{3,}|\n\s*={3,}", after, maxsplit=1)[0]

    for line in after.splitlines():
        line = line.strip()
        if not line:
            continue
        # match numbered or bullet lists
        m = re.match(r"^[0-9]+\.|^[\-\*\u2022]\s*|^\([0-9]+\)\s*", line)
        if m:
            actions.append(re.sub(r"^[0-9]+\.|^[\-\*\u2022]\s*|^\([0-9]+\)\s*", "", line).strip())
        else:
            # if it's a plain sentence, treat as action if short
            if len(line) > 10:
                actions.append(line)
    return actions


def generate_structured_json(agent2_raw_text: str, regulation_text: Optional[str] = None) -> dict:
    """Generate strict JSON structure from Agent 2 raw output.

    - Uses `parse_auditor_output` to extract conflicts when possible.
    - Derives `policy_id` deterministically when not provided.
    - Maps critical actions to risks when counts match; otherwise leaves recommendation
      field empty or uses analysis-derived short recommendation.
    """
    if not isinstance(agent2_raw_text, str):
        raise ValueError("agent2_raw_text must be a string")

    parsed: AuditResult = parse_auditor_output(agent2_raw_text)

    # Determine date_processed (UTC date)
    date_processed = datetime.now(timezone.utc).date().isoformat()

    # regulation_id: sha256(date + '|' + regulation_text_normalized)
    regulation_text_norm = _normalize_text(regulation_text or agent2_raw_text)
    reg_id_source = date_processed + "|" + regulation_text_norm
    regulation_id = hashlib.sha256(reg_id_source.encode("utf-8")).hexdigest()

    # extract critical actions list
    actions = _extract_actions(agent2_raw_text)

    risks = []

    for idx, c in enumerate(parsed.conflicts):
        # Build policy_id from excerpt + affected_policy deterministically
        policy_excerpt = _normalize_text(getattr(c, "policy_excerpt", "") or "")
        affected_policy = _normalize_text(getattr(c, "affected_policy", "") or "")
        policy_id = _make_policy_id(policy_excerpt, affected_policy)

        # divergence_summary: prefer 'nature' or first 140 chars of analysis
        divergence_summary = _normalize_text(getattr(c, "nature", "") or "")
        if not divergence_summary:
            divergence_summary = _normalize_text(getattr(c, "analysis", "") or "")[:140]

        new_rule_excerpt = _normalize_text(getattr(c, "regulation_excerpt", "") or "")
        conflicting_policy_excerpt = policy_excerpt

        # recommendation: map actions if counts match, else try to extract from analysis
        recommendation = ""
        if len(actions) >= len(parsed.conflicts):
            # one-to-one mapping
            recommendation = _normalize_text(actions[idx]) if idx < len(actions) else ""
        else:
            # attempt to extract imperative/summary from analysis
            analysis_text = _normalize_text(getattr(c, "analysis", "") or "")
            # try to find sentences with verbs like update, review, legal
            m = re.search(r"(update|review|legal|revise|change)[^.]{0,120}", analysis_text, flags=re.I)
            if m:
                recommendation = m.group(0).strip()

        risk = {
            "policy_id": policy_id,
            "severity": getattr(c, "severity", "").upper() if getattr(c, "severity", None) else "",
            "divergence_summary": divergence_summary,
            "conflicting_policy_excerpt": conflicting_policy_excerpt,
            "new_rule_excerpt": new_rule_excerpt,
            "recommendation": recommendation,
        }
        risks.append(risk)

    result = {
        "regulation_id": regulation_id,
        "date_processed": date_processed,
        "total_risks_flagged": len(risks),
        "risks": risks,
    }

    # Final strict validation
    ok, errors = validate_structured_json(result)
    if not ok:
        raise ValueError("Generated JSON did not validate: " + "; ".join(errors))

    return result


def validate_structured_json(obj: dict) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if not isinstance(obj, dict):
        return False, ["root: must be a dict"]

    required_root = ["regulation_id", "date_processed", "total_risks_flagged", "risks"]
    for k in required_root:
        if k not in obj:
            errors.append(f"missing root key: {k}")

    # types
    if "regulation_id" in obj and not isinstance(obj["regulation_id"], str):
        errors.append("regulation_id must be a string")
    if "date_processed" in obj:
        dp = obj["date_processed"]
        if not isinstance(dp, str) or not re.match(r"^\d{4}-\d{2}-\d{2}$", dp):
            errors.append("date_processed must be YYYY-MM-DD string")
    if "total_risks_flagged" in obj and not isinstance(obj["total_risks_flagged"], int):
        errors.append("total_risks_flagged must be an integer")
    if "risks" in obj and not isinstance(obj["risks"], list):
        errors.append("risks must be a list")

    # validate each risk
    if isinstance(obj.get("risks"), list):
        for i, r in enumerate(obj["risks"]):
            if not isinstance(r, dict):
                errors.append(f"risks[{i}] must be an object")
                continue
            for rk in ["policy_id", "severity", "divergence_summary", "conflicting_policy_excerpt", "new_rule_excerpt", "recommendation"]:
                if rk not in r:
                    errors.append(f"risks[{i}] missing key: {rk}")
                else:
                    if not isinstance(r[rk], str):
                        errors.append(f"risks[{i}].{rk} must be a string")
            # severity value check
            if "severity" in r and r["severity"] not in ["HIGH", "MEDIUM", "LOW"]:
                errors.append(f"risks[{i}].severity must be HIGH|MEDIUM|LOW")

    # total_risks_flagged matches actual
    if "total_risks_flagged" in obj and "risks" in obj and isinstance(obj["risks"], list):
        if obj["total_risks_flagged"] != len(obj["risks"]):
            errors.append("total_risks_flagged does not match number of risks")

    return (len(errors) == 0, errors)


def to_json_string(obj: dict) -> str:
    """Return pretty-printed JSON string, safe for storage and transport."""
    return json.dumps(obj, ensure_ascii=False, indent=2)
