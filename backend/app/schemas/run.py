from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    rule_id: int
    status: str
    total_rows: int | None
    failed_rows: int | None
    error: str | None
    created_at: datetime
    finished_at: datetime | None
