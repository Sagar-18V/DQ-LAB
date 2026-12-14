from fastapi import APIRouter

from app.models import Run

router = APIRouter()


@router.get("")
async def scorecard():
    # newest runs first, so the first run we see per rule is its latest successful one
    runs = (
        await Run.filter(status="succeeded")
        .order_by("-id")
        .prefetch_related("rule__kpi__domain")
    )
    seen: set[int] = set()
    items = []
    for run in runs:
        if run.rule_id in seen:
            continue
        seen.add(run.rule_id)
        rule = run.rule
        kpi = rule.kpi
        total = run.total_rows or 0
        failed = run.failed_rows or 0
        items.append(
            {
                "rule_id": rule.id,
                "rule_name": rule.rule_name,
                "domain": kpi.domain.name if kpi else None,
                "kpi": kpi.name if kpi else None,
                "run_id": run.id,
                "total_rows": total,
                "failed_rows": failed,
                "passed_rows": total - failed,
                "pass_rate": round(100 * (total - failed) / total, 1)
                if total
                else None,
                "finished_at": run.finished_at,
            }
        )
    return sorted(items, key=lambda i: i["rule_name"])
