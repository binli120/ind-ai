# services/summarize.py
import json

SUMMARY_SYSTEM = """You are drafting eCTD 2.6/2.7 IND summaries.
- Output JSON with keys: sections[], each {title, summary, source_refs[]}
- Every claim must include source_refs as ref_tags present in context.
"""


def summarize(project_id: str, query_scope: dict):
    # Retrieve most relevant sections for module
    ctx = retriever(project_id).search(query_scope)  # returns [{text, ref_tag}]
    msgs = [
        {"role": "system", "content": SUMMARY_SYSTEM},
        {"role": "user", "content": f"Context:\n{format_ctx(ctx)}\n\nWrite the 2.6.x summary."},
    ]
    out = client.chat.completions.create(model="gpt-4.1-mini", messages=msgs, temperature=0.2)
    result = json.loads(out.choices[0].message.content)
    persist_analysis("SUMMARY", result, ctx_refs=[c["ref_tag"] for c in ctx])
    return result
