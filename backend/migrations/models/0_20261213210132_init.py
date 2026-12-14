from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "dq_domain" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(120) NOT NULL UNIQUE,
    "is_active" BOOL NOT NULL,
    "created_at" TIMESTAMPTZ NOT NULL
);
CREATE TABLE IF NOT EXISTS "dq_kpi" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(120) NOT NULL,
    "is_active" BOOL NOT NULL,
    "domain_id" INT NOT NULL REFERENCES "dq_domain" ("id") ON DELETE CASCADE,
    CONSTRAINT "uid_dq_kpi_domain__37f626" UNIQUE ("domain_id", "name")
);
CREATE TABLE IF NOT EXISTS "dq_rule" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "rule_name" VARCHAR(120) NOT NULL UNIQUE,
    "rule_query" TEXT NOT NULL,
    "status" VARCHAR(20) NOT NULL,
    "created_at" TIMESTAMPTZ NOT NULL,
    "updated_at" TIMESTAMPTZ NOT NULL,
    "kpi_id" INT REFERENCES "dq_kpi" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "aerich" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSONB NOT NULL
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """


MODELS_STATE = (
    "eJztmF1v0zAUhv9KlashDbSVDRB3bddB2daiLcA0hCw3cVuriZ05DlsF/e/YTjznqyEddL"
    "SlV1uPz4ntx8f2e/zD8qmLvPDFCfUhJtbbxg+LQB+Jf3It+w0LBoGxSwOHQ0+5urfANW7D"
    "kDPocNEwgl6IhMlFocNwwDGVXZDI86SROsIRk7ExRQTfRghwOkZ8gpho+PpNmDFx0T0K9c"
    "9gCkYYeW5mtNiVfSs74LNA2XqEnypH2dsQONSLfGKcgxmfUPLgjQmX1jEiiEGO5Oc5i+Tw"
    "5eiSqeoZxSM1LvEQUzEuGsHI46npDoGxWQD0Bza46toAWEsAciiRcMVQQzX7sRzC8+bh0e"
    "ujNy9fHb0RLmqYD5bX87hrAyYOVHj6tjVX7ZDD2EMxNlDV3wLWzgSycq7aP0dWDDlPVnNc"
    "X7Q+vAceImM+ET8PmwcVID+3LjvvW5d7wuuZ7JKK9I83Rj9pasZtknYqZUMgtgn+XoK4Ta"
    "mHIFmQvem4HOqhCHwMa20wsM3e1WQ1/hXQroDbHgzO5Zf9MLz1lKFn5yB/umh3BX3FXjhh"
    "jtLpbYA7DEkkAPIi8RPRwrGPypFnI3PM3ST0hf5nVQuwynQXE3QHxJsl61yxIHbvontlty"
    "4+ZlblpGV3ZUtTWWc5696r3MZ4+EjjS89+35A/GzeDflfhpSEfM9Wj8bNvLDkmGHEKCL0D"
    "0E2dCNqqqc3lNTGaps40aRhCZ3oHmQsyLSY9pgEOS7ZiEnV6dok8qLgWUyC5K88CvIFrP9"
    "fZrq06ByQ02qSLMBab/Kaft0ACx2pKsm/ZUwpVidpICFZKjWni81d1xlfLKBg1pm875fHf"
    "Ko9/fRjvtMfWaY/4dAFLHRaZmN+fGZuQ2X/h2Cjc7XnIRcKnlCE8JmdopkD3xJggccpyuF"
    "D0bhjgRXe5MDN493B7ZVNLzF/MGsWp22lddVonXWteRzKxyEN/qJkuxSdqgE4mse6cV6qZ"
    "FKoS0aQRVqompp12zzObdNpViSS5pGBZpZQJ2j3U1BFLCpmYKpsVQdvofkEWZ6O2QphWvQ"
    "p0r+2MVNJE9y5a188yjwLng/477Z5agc75oJ0DL65pHpXcL4uz20Q8HXDLZXDErSfJ71rp"
    "XZHdxeTePYotRr9dj2LpVY8C95Grno3crfq6rLpmlFr2ZPSZF87lKlAT8Kjyc81E+4qrz+"
    "Rd8g9Lz3pvyGtGtm7ZafJp2ZpzlXVVCzHsTKySyipp2a+qraDx2ZVWm7SV9ytKq++Ihcmz"
    "RV3pmQrZCrGfE57Hx3WU5/HxYukp27LaU26qJQgn7ltI9/CgVtl6UFG2HhSVPSUckRKB9+"
    "Fq0F8g6U1IXtlhhzd+NjwcbuK7cwVcCaO6cM3XqDldJj/QLlMGT3mZzX8Bhk4SBQ=="
)
