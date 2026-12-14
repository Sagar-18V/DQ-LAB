from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "dq_run" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "status" VARCHAR(20) NOT NULL,
    "total_rows" INT,
    "failed_rows" INT,
    "error" TEXT,
    "created_at" TIMESTAMPTZ NOT NULL,
    "finished_at" TIMESTAMPTZ,
    "rule_id" INT NOT NULL REFERENCES "dq_rule" ("id") ON DELETE CASCADE
);
        CREATE TABLE IF NOT EXISTS "dq_run_row" (
    "id" BIGSERIAL NOT NULL PRIMARY KEY,
    "data" JSONB NOT NULL,
    "run_id" INT NOT NULL REFERENCES "dq_run" ("id") ON DELETE CASCADE
);
        ALTER TABLE "dq_rule" ADD "source_table" VARCHAR(120);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "dq_rule" DROP COLUMN "source_table";
        DROP TABLE IF EXISTS "dq_run";
        DROP TABLE IF EXISTS "dq_run_row";"""


MODELS_STATE = (
    "eJztm1tz2jgUgP8K46d0ZrdDSEiy+waEtGwS2CHe3U47HY+wBWgwEpHlJkyX/76SsPHd2F"
    "yyxvFTw9E5WPp0rHNB/anMiQFN6+MtmQOEld9rPxUM5pD/ERr5paaAxcKTCwEDI1OqGs+a"
    "4amNLEaBzvjAGJgW5CIDWjpFC4aIeAS2TVMIic4VEZ54IhujZxtqjEwgm0LKB75952KEDf"
    "gKLffjYqaNETSNwGyRIZ4t5RpbLqSsh9mdVBRPG2k6Me059pQXSzYleKONMBPSCcSQAgbF"
    "1zNqi+mL2TlLdVe0nqmnsp6iz8aAY2CbzLfckebJFE3rD1TtqatqmpIDkE6wgMunasnVT8"
    "QUfm2cX15f3lxcXd5wFTnNjeR6tX60B2ZtKPH0VWUlxwEDaw3J2IMq/41g7UwBjefq6ofI"
    "8imHyboci4t2Dl41E+IJm/KP5416Csi/W8PO59bwjGt9EI8k3P3XL0bfGWqsxwRtn8taGn"
    "9N0I8YxG1CTAhwgvf67UKoR9xwF9auwIPtvbsuWRf/EWinwG0PBg/im+eW9WxKQU8NQf7r"
    "sd3l9CV7roQY9Lu3B1ynUCDRAIsSv+UjDM1hPPKgZYi54Zh+dP841gYc0935Ao0BNpfOPq"
    "dsiNp77D6prcc/A7ty21K7YqQhpcuQ9Owq9GJsvqT2T0/9XBMfa18H/a7ESyw2ofKJnp76"
    "VRFzAjYjGiYvGjB8J4IrdamtRJgYz3xnmhCMgD57AdTQAiOee8wWyIp5FR2ru/shNIHkGn"
    "UBJ1beL9AJ7v3K9XZX6vqAgEYaJAljdGjemIclAIOJXJJ4tniSD1VMtuEQTE01Zo7OQfOM"
    "b4qXwcg5fa8yj3ebefzfh3GVe5Qu91ifLlquwyJgs/3MOAXPPsCxEYntYchRwneEQjTB93"
    "ApQff4nADW43w4UvSeGOCkWM7FFLxsolfQtfj6+arh2nU7radO67arrLKkTNQ24Z4505B/"
    "RQbQziKKzvmoOZNEFZM0uQhTsybqKlXtmVM67dKSJLGlWt5MKWBUNWqyJEsSGV8qXUZBq/"
    "A1wYuDVqVITNO6At0vaiBVcomePba+fAg0BR4G/U+uum8HOg+Ddgi8RWyq8wNH4sjh42G7"
    "neAXLOK8gZ/zrIjZMeE8BfTG4u38WzEoGDPlTTBnopwCOcq46kEmoy9XD9K/6/bC2HHXg5"
    "bVrhdl111Gvm13Zh9oKOcr+D2Dnar9okWs4xb7Tht4z0o/W8u+YGSzVvmeP+1T4uO9K/wy"
    "dVKOXOHH3sFwCG6p76vbF+Uq708kHeeqNnTncnL5OCMMmBolLzGgEz04aFTF6ujPHWOATJ"
    "615uQasqrARsFCSgnN04baGJShCfLWDaiqWk927NOs27JU62OEkTXdadtDpgfY9xN6Awu0"
    "zTHleXSfZYc+V+rqs6h+j99eoru/Oe5Zo2f8ibhocLNW6T6n2qNMj820cpbpQ/6ilIfzsS"
    "v1oTxW4op1h+O2el0kusWq2dto8l7K9t8ajYuL60b94uqmeXl93bypbw6/6FDaKdjufRIH"
    "YSCKbS/uxUCU/x9Pg37CXTBHP5xRIJ3V/q2ZyDrF8JNCVZBIT+fDmXsoQRBfEE7nxTuXM9"
    "5X1+/yhPtD3L0rV7s4Gux3vXV3zGjWghTp07ho5oykRjPg6RQmkr2XMHa07vMPSC0nX8za"
    "fvaZlOK6U6j33GxmaT43m8ndZzEWjEjipcpB2FEvId3zeqYLTfWUC0316GUbghnEMU2c5D"
    "zLZ1KlWjlTrRz/6+7wwWz1HzaFEKc="
)
