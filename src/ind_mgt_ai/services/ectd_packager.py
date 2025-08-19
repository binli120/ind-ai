from zipfile import ZipFile

ECTD_TREE = {
    "m1": ["cover-letter.pdf", "1571.pdf", "3674.pdf"],
    "m2": ["21-cfr-312-summary.pdf"],
    "m2/2.6": [
        "2.6.1-introduction.pdf",
        "2.6.2-pharmacology.pdf",
        "2.6.3-tabulated.pdf",
        "2.6.4-toxicology.pdf",
    ],
    "m5": ["protocol.pdf", "ib.pdf"],
}


def make_package(project_id: str) -> bytes:
    # verify required docs are present (or generate placeholders)
    buf = io.BytesIO()
    with ZipFile(buf, "w") as z:
        for path, files in ECTD_TREE.items():
            for f in files:
                z.writestr(f"{path}/{f}", fetch_or_generate(project_id, f))
    return buf.getvalue()
