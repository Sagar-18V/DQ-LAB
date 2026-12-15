from fastapi import APIRouter

from app.models import UserAudit

router = APIRouter()


@router.get("")
async def list_audit(
    limit: int = 20,
    offset: int = 0,
    email: str | None = None,
    errors_only: bool = False,
):
    limit = max(1, min(limit, 100))
    offset = max(0, offset)
    qs = UserAudit.all()
    if email:
        qs = qs.filter(email__icontains=email)
    if errors_only:
        qs = qs.filter(status_code__gte=400)
    total = await qs.count()
    objs = await qs.order_by("-id").offset(offset).limit(limit)
    rows = [
        {
            "id": r.id,
            "created_at": r.created_at,
            "email": r.email,
            "api": r.api,
            "method": r.method,
            "query_string": r.query_string,
            "input": r.input,
            "status_code": r.status_code,
            "duration_ms": r.duration_ms,
        }
        for r in objs
    ]
    return {"total": total, "limit": limit, "offset": offset, "rows": rows}
