# services/gap_rules.py
import yaml

from ind_mgt_ai.services.sections import load_sections  # Adjust import path as needed

R = yaml.safe_load(open("services/gap_rules.yaml"))


def evaluate_gaps(project_id: str) -> list[dict]:
    sections = load_sections(project_id)
    issues = []
    # Simple example: presence/absence + keyword checks
    # (In practice, wire richer rule engine.)
    ...
    return issues
