from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial"), ("organisation", "0001_initial"), ("auth", "0012_alter_user_first_name_max_length")]
    operations = [
        migrations.AddField(model_name="user", name="home_branch", field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, to="organisation.branch")),
        migrations.AddField(model_name="user", name="department", field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, to="organisation.department")),
        migrations.CreateModel(name="RoleAssignment", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("is_global", models.BooleanField(default=False)),
            ("valid_from", models.DateTimeField(default=django.utils.timezone.now)),
            ("valid_until", models.DateTimeField(blank=True, null=True)),
            ("revoked_at", models.DateTimeField(blank=True, null=True)),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="role_assignments", to="accounts.user")),
            ("group", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="auth.group")),
            ("branch", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, to="organisation.branch")),
            ("department", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, to="organisation.department")),
            ("assigned_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="roles_granted", to="accounts.user")),
            ("revoked_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="roles_revoked", to="accounts.user")),
        ], options={
            "constraints": [
                models.CheckConstraint(condition=models.Q(is_global=True, branch__isnull=True, department__isnull=True) | (models.Q(is_global=False) & (models.Q(branch__isnull=False) | models.Q(department__isnull=False))), name="valid_role_scope"),
                models.CheckConstraint(condition=models.Q(valid_until__isnull=True) | models.Q(valid_until__gt=models.F("valid_from")), name="valid_role_dates"),
                models.CheckConstraint(condition=models.Q(revoked_at__isnull=True, revoked_by__isnull=True) | models.Q(revoked_at__isnull=False, revoked_by__isnull=False), name="valid_role_revocation"),
            ],
            "indexes": [models.Index(fields=["user", "revoked_at", "valid_from"], name="role_user_active_idx")],
        }),
    ]
