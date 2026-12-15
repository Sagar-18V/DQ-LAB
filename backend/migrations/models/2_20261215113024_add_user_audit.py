from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "dq_user_audit" (
    "id" BIGSERIAL NOT NULL PRIMARY KEY,
    "created_at" TIMESTAMPTZ NOT NULL,
    "email" VARCHAR(255) NOT NULL,
    "api" VARCHAR(255) NOT NULL,
    "method" VARCHAR(10) NOT NULL,
    "query_string" TEXT,
    "input" TEXT,
    "status_code" INT NOT NULL,
    "duration_ms" INT NOT NULL
);
CREATE INDEX IF NOT EXISTS "idx_dq_user_aud_created_7d0fb3" ON "dq_user_audit" ("created_at");
CREATE INDEX IF NOT EXISTS "idx_dq_user_aud_email_693335" ON "dq_user_audit" ("email");"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS "dq_user_audit";"""


MODELS_STATE = (
    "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"
    "P6BSVfgLVvhf1ZnN/weC7qY0"
)
