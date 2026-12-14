from tortoise import fields, models


class Domain(models.Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=120, unique=True)
    is_active = fields.BooleanField(default=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "dq_domain"


class Kpi(models.Model):
    id = fields.IntField(pk=True)
    domain = fields.ForeignKeyField(
        "models.Domain", related_name="kpis", on_delete=fields.CASCADE
    )
    name = fields.CharField(max_length=120)
    is_active = fields.BooleanField(default=True)

    class Meta:
        table = "dq_kpi"
        unique_together = (("domain", "name"),)


class Rule(models.Model):
    id = fields.IntField(pk=True)
    # nullable for now so the current UI keeps working; make it required once the UI has dropdowns
    kpi = fields.ForeignKeyField(
        "models.Kpi", related_name="rules", null=True, on_delete=fields.CASCADE
    )
    rule_name = fields.CharField(max_length=120, unique=True)
    rule_query = fields.TextField()
    source_table = fields.CharField(max_length=120, null=True)
    status = fields.CharField(max_length=20, default="draft")
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "dq_rule"
