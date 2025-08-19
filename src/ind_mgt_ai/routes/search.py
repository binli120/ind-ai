import fastapi

router = fastapi.APIRouter()


# routers/search.py
@router.get("/projects/{project_id}/search")
async def search(project_id: str, q: str, auth=Depends(get_authed)):
    col = collection(auth.tenant_id, project_id)
    res = col.query(query_texts=[q], n_results=8)
    return [
        {"text": t, "ref": m["ref_tag"]} for t, m in zip(res["documents"][0], res["metadatas"][0])
    ]
