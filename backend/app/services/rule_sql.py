import re

from fastapi import HTTPException
from tortoise.transactions import in_transaction

FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|copy|call|do)\b",
    re.IGNORECASE,
)


def clean_sql(sql: str) -> str:
    sql = sql.strip().rstrip(";").strip()
    if not sql:
        raise HTTPException(400, "SQL is empty")
    if ";" in sql:
        raise HTTPException(400, "Only one statement is allowed")
    if not re.match(r"(?is)^(select|with)\b", sql):
        raise HTTPException(400, "Only SELECT queries are allowed")
    if FORBIDDEN.search(sql):
        raise HTTPException(400, "Query contains a forbidden keyword")
    return sql


async def run_preview(sql: str, limit: int = 20) -> dict:
    sql = clean_sql(sql)
    limit = max(1, min(limit, 100))
    try:
        async with in_transaction("default") as conn:
            await conn.execute_query("SET TRANSACTION READ ONLY")
            await conn.execute_query("SET LOCAL statement_timeout = 5000")
            counted = await conn.execute_query_dict(
                f"SELECT COUNT(*) AS n FROM ({sql}) AS q"
            )
            rows = await conn.execute_query_dict(
                f"SELECT * FROM ({sql}) AS q LIMIT {limit}"
            )
    except Exception as e:
        raise HTTPException(400, f"SQL error: {e}") from e

    return {
        "columns": list(rows[0].keys()) if rows else [],
        "rows": rows,
        "total_failing": counted[0]["n"],
        "limit": limit,
    }
