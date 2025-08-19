# src/ind_mgt_ai/routers/gap.py
from fastapi import APIRouter, Depends, HTTPException, Query

from ..deps.auth import get_authed
from ..services import gap as gap_service

router = APIRouter(tags=["gap"])


@router.get("/projects/{project_id}/gap")
async def get_gap_analysis(
    project_id: str,
    include_suggestions: bool = Query(True, description="Include AI/heuristic suggestions"),
    auth=Depends(get_authed),
):
    """
    Run gap analysis for a project against CFR/ICH rules (services/gap_rules.yaml).
    Returns a readiness score, list of issues, and optional suggestions.
    """
    try:
        result = await gap_service.run_gap_analysis(
            tenant_id=auth.tenant_id,
            project_id=project_id,
            include_suggestions=include_suggestions,
            user_id=getattr(auth, "user_id", None),
        )
        return result
    except gap_service.ProjectNotFound as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        # Log via middleware/observability in production
        raise HTTPException(status_code=500, detail=f"Gap analysis failed: {e}")
