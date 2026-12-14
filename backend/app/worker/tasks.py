import asyncio

from fastapi.encoders import jsonable_encoder
from tortoise import Tortoise, timezone
from tortoise.transactions import in_transaction

from app.db.session import TORTOISE_ORM
from app.models import Run, RunRow
from app.services.rule_sql import clean_sql
from app.worker.celery_app import celery_app

MAX_STORED_ROWS = 1000


async def _publish(run_id: int) -> None:
    await Tortoise.init(config=TORTOISE_ORM)
    try:
        run = await Run.get(id=run_id).prefetch_related("rule")
        rule = run.rule
        run.status = "running"
        await run.save()
        try:
            sql = clean_sql(rule.rule_query)

            # phase 1: read-only, so the rule SQL can never change data
            async with in_transaction("default") as conn:
                await conn.execute_query("SET TRANSACTION READ ONLY")
                await conn.execute_query("SET LOCAL statement_timeout = 30000")
                total = (
                    await conn.execute_query_dict(
                        f"SELECT COUNT(*) AS n FROM {rule.source_table}"
                    )
                )[0]["n"]
                failed = (
                    await conn.execute_query_dict(
                        f"SELECT COUNT(*) AS n FROM ({sql}) AS q"
                    )
                )[0]["n"]
                rows = await conn.execute_query_dict(
                    f"SELECT * FROM ({sql}) AS q LIMIT {MAX_STORED_ROWS}"
                )

            # phase 2: save results together, or not at all
            async with in_transaction("default") as conn:
                await RunRow.bulk_create(
                    [RunRow(run=run, data=jsonable_encoder(r)) for r in rows],
                    using_db=conn,
                )
                run.status = "succeeded"
                run.total_rows = total
                run.failed_rows = failed
                run.finished_at = timezone.now()
                await run.save(using_db=conn)
                rule.status = "published"
                await rule.save(using_db=conn)
        except Exception as e:  # noqa: BLE001
            run.status = "failed"
            run.error = str(e)
            run.finished_at = timezone.now()
            await run.save()
    finally:
        await Tortoise.close_connections()


@celery_app.task(name="publish_rule")
def publish_rule(run_id: int) -> None:
    asyncio.run(_publish(run_id))
