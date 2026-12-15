from tortoise import fields, models


class UserAudit(models.Model):
    id = fields.BigIntField(pk=True)
    created_at = fields.DatetimeField(auto_now_add=True, db_index=True)
    email = fields.CharField(max_length=255, db_index=True)
    api = fields.CharField(max_length=255)
    method = fields.CharField(max_length=10)
    query_string = fields.TextField(null=True)
    input = fields.TextField(null=True)
    status_code = fields.IntField()
    duration_ms = fields.IntField()

    class Meta:
        table = "dq_user_audit"
