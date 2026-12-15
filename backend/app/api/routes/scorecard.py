from fastapi import APIRouter

from app.models import Run

router = APIRouter()


@router.get("")
async def scorecard(
    domain_id: int | None = None,
    kpi_id: int | None = None,
    q: str | None = None,
    failing_only: bool = False,
):
    qs = Run.filter(status="succeeded")
    if domain_id is not None:
        qs = qs.filter(rule__kpi__domain_id=domain_id)
    if kpi_id is not None:
        qs = qs.filter(rule__kpi_id=kpi_id)
    if q:
        qs = qs.filter(rule__rule_name__icontains=q)

    # newest runs first, so the first run we see per rule is its latest successful one
    runs = await qs.order_by("-id").prefetch_related("rule__kpi__domain")
    seen: set[int] = set()
    items = []
    for run in runs:
        if run.rule_id in seen:
            continue
        seen.add(run.rule_id)  # newest run wins, even if it is filtered out below
        rule = run.rule
        kpi = rule.kpi
        total = run.total_rows or 0
        failed = run.failed_rows or 0
        if failing_only and failed == 0:
            continue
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
                "pass_rate": round(100 * (total - failed) / total, 1) if total else None,
                "finished_at": run.finished_at,
            }
        )
    return sorted(items, key=lambda i: i["rule_name"])
