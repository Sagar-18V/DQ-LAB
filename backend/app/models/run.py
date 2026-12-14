from tortoise import fields, models


class Run(models.Model):
    id = fields.IntField(pk=True)
    rule = fields.ForeignKeyField(
        "models.Rule", related_name="runs", on_delete=fields.CASCADE
    )
    status = fields.CharField(
        max_length=20, default="queued"
    )  # queued, running, succeeded, failed
    total_rows = fields.IntField(null=True)
    failed_rows = fields.IntField(null=True)
    error = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    finished_at = fields.DatetimeField(null=True)

    class Meta:
        table = "dq_run"


class RunRow(models.Model):
    id = fields.BigIntField(pk=True)
    run = fields.ForeignKeyField(
        "models.Run", related_name="rows", on_delete=fields.CASCADE
    )
    data = fields.JSONField()

    class Meta:
        table = "dq_run_row"
