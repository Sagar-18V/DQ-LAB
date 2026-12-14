import csv
import io
import re

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.models import Run, RunRow
from app.schemas.run import RunOut

router = APIRouter()


@router.get("/{run_id}", response_model=RunOut)
async def get_run(run_id: int):
    run = await Run.get_or_none(id=run_id)
    if run is None:
        raise HTTPException(404, "Run not found")
    return run


@router.get("/{run_id}/rows")
async def run_rows(run_id: int, limit: int = 20, offset: int = 0):
    if not await Run.filter(id=run_id).exists():
        raise HTTPException(404, "Run not found")
    limit = max(1, min(limit, 100))
    offset = max(0, offset)
    qs = RunRow.filter(run_id=run_id)
    total = await qs.count()
    objs = await qs.order_by("id").offset(offset).limit(limit)
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "rows": [o.data for o in objs],
    }


def _safe(value):
    # stop spreadsheet apps from running text such as "=SUM(...)" as a formula
    if value is None:
        return ""
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@"):
        return "'" + value
    return value


@router.get("/{run_id}/export")
async def export_run(run_id: int):
    run = await Run.get_or_none(id=run_id).prefetch_related("rule")
    if run is None:
        raise HTTPException(404, "Run not found")

    first = await RunRow.filter(run_id=run_id).order_by("id").first()
    columns = list(first.data.keys()) if first else []

    async def generate():
        buf = io.StringIO()
        csv.writer(buf).writerow(columns)
        yield buf.getvalue()

        last_id = 0
        while True:
            batch = await (
                RunRow.filter(run_id=run_id, id__gt=last_id).order_by("id").limit(500)
            )
            if not batch:
                break
            buf = io.StringIO()
            writer = csv.writer(buf)
            for r in batch:
                writer.writerow([_safe(r.data.get(c)) for c in columns])
            last_id = batch[-1].id
            yield buf.getvalue()

    name = re.sub(r"[^A-Za-z0-9_-]", "_", run.rule.rule_name.strip())
    return StreamingResponse(
        generate(),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{name}_run{run_id}.csv"'
        },
    )
