from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RuleIn(BaseModel):
    rule_name: str
    rule_query: str
    kpi_id: int | None = None
    source_table: str | None = Field(default=None, pattern=r"^[A-Za-z_][A-Za-z0-9_]*$")


class RuleOut(RuleIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_at: datetime


class PreviewIn(BaseModel):
    rule_query: str
    limit: int = 20
