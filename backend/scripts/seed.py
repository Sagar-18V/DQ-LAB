import asyncio

from app.db.session import TORTOISE_ORM
from app.models import Domain, Kpi
from tortoise import Tortoise

SQL = """
CREATE TABLE IF NOT EXISTS materials (
  material_id TEXT PRIMARY KEY,
  description TEXT,
  plant TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lead_times (
  id SERIAL PRIMARY KEY,
  plant TEXT NOT NULL,
  material_id TEXT NOT NULL,
  lead_time NUMERIC
);
TRUNCATE materials, lead_times RESTART IDENTITY;
INSERT INTO materials VALUES
  ('1002580', 'Sugar', '0208'),
  ('1708762', 'Concentrate', '0384'),
  ('1003001', 'Citric acid', '0208'),
  ('1004002', 'PET bottle', '0384'),
  ('1005005', NULL, '0208');
INSERT INTO lead_times (plant, material_id, lead_time) VALUES
  ('0208', '1002580', 4.9),
  ('0208', '1003001', 0),
  ('0384', '1708762', -2),
  ('0384', '1004002', 6),
  ('0208', '1005005', NULL);
"""


async def main():
    await Tortoise.init(config=TORTOISE_ORM)
    await Tortoise.get_connection("default").execute_script(SQL)

    supply, _ = await Domain.get_or_create(name="Supply planning")
    await Kpi.get_or_create(domain=supply, name="Lead time")
    await Kpi.get_or_create(domain=supply, name="Master data")

    await Tortoise.close_connections()
    print("seeded")


asyncio.run(main())
