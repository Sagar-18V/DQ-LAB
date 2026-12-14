from fastapi import APIRouter, HTTPException

from app.models import Kpi, Rule, Run
from app.schemas.rule import PreviewIn, RuleIn, RuleOut
from app.schemas.run import RunOut
from app.services.rule_sql import run_preview
from app.worker.tasks import publish_rule

router = APIRouter()


@router.get("", response_model=list[RuleOut])
async def list_rules(kpi_id: int | None = None):
    qs = Rule.all()
    if kpi_id is not None:
        qs = qs.filter(kpi_id=kpi_id)
    return await qs.order_by("-id")


@router.post("", response_model=RuleOut, status_code=201)
async def create_rule(body: RuleIn):
    if await Rule.filter(rule_name=body.rule_name).exists():
        raise HTTPException(409, "Rule name already exists")
    if body.kpi_id is not None and not await Kpi.filter(id=body.kpi_id).exists():
        raise HTTPException(404, "KPI not found")
    return await Rule.create(**body.model_dump())


@router.post("/preview")
async def preview_rule(body: PreviewIn):
    return await run_preview(body.rule_query, body.limit)


@router.post("/{rule_id}/publish", response_model=RunOut, status_code=202)
async def publish(rule_id: int):
    rule = await Rule.get_or_none(id=rule_id)
    if rule is None:
        raise HTTPException(404, "Rule not found")
    if not rule.source_table:
        raise HTTPException(400, "Rule has no source_table")
    run = await Run.create(rule=rule)
    publish_rule.delay(run.id)
    return run
