"""Pure adapters for saved reports and human-review occurrence identities."""

from collections import Counter
from copy import deepcopy
import hashlib
import json
from typing import Any, Dict


def compute_fingerprint(finding: Dict[str, Any]) -> str:
    """Compute a stable baseline fingerprint for a finding."""
    rule = finding.get("rule", "unknown")
    template = finding.get("page_template", "/")
    selector = finding.get("selector") or "unknown"
    key = f"{rule}:{template}:{selector}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def normalize_report(data):
    """Accept both engine snapshots and saved JSON without mutating either."""
    if not isinstance(data, dict):
        raise ValueError("Audit JSON must be an object")
    result = deepcopy(data)
    summary = result.pop("summary", {})
    if not isinstance(summary, dict):
        raise ValueError("Audit summary must be an object")
    for key, value in summary.items():
        result.setdefault(key, value)
    return result


def review_entries(findings):
    """Return unique IDs; legacy shared fingerprints are grouping keys, not IDs."""
    fingerprints = Counter(f.get("fingerprint") for f in findings)
    entries = []
    seen = set()
    for index, finding in enumerate(findings, 1):
        identity = finding.get("finding_id")
        if not identity:
            fingerprint = finding.get("fingerprint")
            if fingerprint and fingerprints[fingerprint] == 1:
                identity = fingerprint  # Preserve previously exported unique IDs.
            else:
                payload = json.dumps(finding, sort_keys=True, ensure_ascii=False)
                digest = hashlib.sha256(f"{index}:{payload}".encode("utf-8")).hexdigest()
                identity = f"review-{digest[:20]}"
        if identity in seen:
            raise ValueError(f"Duplicate finding_id {identity!r}; refusing an ambiguous merge")
        seen.add(identity)
        entries.append((identity, finding))
    return entries


def incomplete_reason(results):
    """Explain why a snapshot cannot authorize a successful gate or baseline."""
    if results.get("execution_status") in {"failed", "partial"}:
        return f"audit execution is {results['execution_status']}"
    if results.get("pages_audited") == 0:
        return "no pages were audited"
    for warning in results.get("warnings", []):
        if (warning.get("status") == "failed"
                or warning.get("rule") in {"execution-failure", "fetch-error"}
                or "Rule evaluation crashed" in warning.get("message", "")):
            return "page or rule execution failed"
    if results.get("evidence_complete") is False or any(
        finding.get("truncated")
        for bucket in ("violations", "manual_reviews", "known_issues")
        for finding in results.get(bucket, [])
    ):
        return "finding evidence was truncated; increase --max-findings-per-rule"
    return None
