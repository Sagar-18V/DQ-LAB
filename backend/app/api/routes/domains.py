from fastapi import APIRouter, HTTPException

from app.models import Domain, Kpi
from app.schemas.catalog import DomainIn, DomainOut, KpiIn, KpiOut

router = APIRouter()


@router.get("", response_model=list[DomainOut])
async def list_domains():
    return await Domain.all().order_by("name")


@router.post("", response_model=DomainOut, status_code=201)
async def create_domain(body: DomainIn):
    if await Domain.filter(name=body.name).exists():
        raise HTTPException(409, "Domain already exists")
    return await Domain.create(**body.model_dump())


@router.get("/{domain_id}/kpis", response_model=list[KpiOut])
async def list_kpis(domain_id: int):
    if not await Domain.filter(id=domain_id).exists():
        raise HTTPException(404, "Domain not found")
    return await Kpi.filter(domain_id=domain_id).order_by("name")


@router.post("/{domain_id}/kpis", response_model=KpiOut, status_code=201)
async def create_kpi(domain_id: int, body: KpiIn):
    if not await Domain.filter(id=domain_id).exists():
        raise HTTPException(404, "Domain not found")
    if await Kpi.filter(domain_id=domain_id, name=body.name).exists():
        raise HTTPException(409, "KPI already exists in this domain")
    return await Kpi.create(domain_id=domain_id, **body.model_dump())


@router.get("/tree")
async def catalog_tree():
    domains = await Domain.all().prefetch_related("kpis").order_by("name")
    return [
        {
            "id": d.id,
            "name": d.name,
            "kpis": [{"id": k.id, "name": k.name} for k in d.kpis],
        }
        for d in domains
    ]
