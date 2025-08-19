# src/ind_mgt_ai/services/gap.py
from __future__ import annotations

from typing import Any

from loguru import logger

from . import gap_rules

# If you have DB utilities, import them here (examples):
# from ..deps.db import tenant_session
# from ..models import Section, Document


class ProjectNotFound(Exception):
    pass


# --- Data access stubs -------------------------------------------------
# Replace these with real DB queries (SQLAlchemy, etc.)


async def _load_project_sections(tenant_id: str, project_id: str) -> List[Dict[str, Any]]:
    """
    Return minimal section records needed by gap evaluation.
    Expected keys per item: label, text, ref_tag, page_hint (optional)
    """
    # Example (REPLACE with real DB calls):
    # async with tenant_session(tenant_id) as s:
    #     rows = await s.execute(select(Section).join(Document).where(Document.project_id==project_id))
    #     return [{"label": r.label, "text": r.text, "ref_tag": r.ref_tag, "page_hint": r.page_hint} for r in rows.scalars()]
    # For now, we raise if not implemented.
    raise ProjectNotFound(f"Project {project_id} not found or has no sections")


# --- Readiness scoring -------------------------------------------------


def _score_from_issues(issues: list[dict[str, Any]]) -> int:
    """
    Convert issues into a 0-100 readiness score.
    Simple heuristic: start at 100, subtract severity-weighted penalties.
    severity: high=10, medium=5, low=2 (clamped to >= 0).
    """
    penalties = 0
    sev_weight = {"high": 10, "medium": 5, "low": 2}
    for iss in issues:
        sev = (iss.get("severity") or "medium").lower()
        penalties += sev_weight.get(sev, 5)
    score = max(0, 100 - penalties)
    return score


# --- Optional suggestions ----------------------------------------------


def _draft_suggestions(issues: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Lightweight, deterministic suggestions based on rule metadata.
    (No LLM needed; safe for local/offline dev.)
    """
    out: list[dict[str, Any]] = []
    for iss in issues:
        rule = iss.get("rule_id", "UNKNOWN")
        title = iss.get("title", "Gap detected")
        sev = iss.get("severity", "medium")
        # Heuristic suggestion text:
        if "SECONDARY" in rule or "justification" in title.lower():
            tip = "Add a clear justification for absence of secondary pharmacodynamics or provide supporting references."
        elif "PRIMARY-PHARM" in rule:
            tip = "Confirm that a Primary Pharmacodynamics section exists and summarizes key in vitro/in vivo findings."
        else:
            tip = "Add the missing section(s) or expand content to meet CFR/ICH expectations; include references to source data."
        out.append({"rule_id": rule, "title": title, "severity": sev, "suggestion": tip})
    return out


async def run_gap_analysis(
    tenant_id: str,
    project_id: str,
    include_suggestions: bool = True,
    user_id: str | None = None,
) -> dict[str, Any]:
    """
    Orchestrates a gap analysis:
      1) Load sections for the project
      2) Evaluate rules via services/gap_rules.py
      3) Compute readiness score
      4) Attach suggestions (optional)
    """
    logger.info("[GAP] tenant=%s project=%s user=%s", tenant_id, project_id, user_id or "-")

    sections = await _load_project_sections(tenant_id, project_id)
    # gap_rules.evaluate_gaps expects to read sections internally or accept them—adapt as needed.
    # If your gap_rules takes project_id only, keep as-is. Otherwise, pass sections.
    issues = gap_rules.evaluate_gaps(project_id)  # or evaluate_gaps_from_sections(sections)

    readiness_score = _score_from_issues(issues)
    payload: dict[str, Any] = {
        "project_id": project_id,
        "readiness_score": readiness_score,
        "issues": issues,  # each: {rule_id, title, severity, refs[], details?}
    }

    if include_suggestions:
        payload["suggestions"] = _draft_suggestions(issues)

    logger.info("[GAP] project=%s readiness=%s issues=%d", project_id, readiness_score, len(issues))
    return payload
