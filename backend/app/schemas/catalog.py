from pydantic import BaseModel, ConfigDict


class DomainIn(BaseModel):
    name: str


class DomainOut(DomainIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: bool


class KpiIn(BaseModel):
    name: str


class KpiOut(KpiIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    domain_id: int
    is_active: bool
