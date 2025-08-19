# services/consistency.py
import re

DOSE_RE = r"(\d+(\.\d+)?)\s*(mg/kg|mg|µg/kg|µg)"
SPECIES = ["mouse", "rat", "cynomolgus", "human"]


def extract_entities(text: str):
    doses = [m[0] for m in re.findall(DOSE_RE, text)]
    species = [s for s in SPECIES if s in text.lower()]
    return {"doses": doses, "species": species}


def build_consistency_map(docs: list[dict]):
    # docs: [{"id","label","text", "ref_tag"}]
    facts = {}
    for d in docs:
        ent = extract_entities(d["text"])
        for dose in ent["doses"]:
            facts.setdefault(("dose", dose), []).append(d["ref_tag"])
    findings = []
    # simple contradiction: same study name with multiple unique doses
    for (k, val), refs in facts.items():
        # if same study has >1 distinct dose values, flag
        pass
    return {"issues": [...], "refs": facts}
