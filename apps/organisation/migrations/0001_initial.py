from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(name="CompanySettings", fields=[
            ("id", models.PositiveSmallIntegerField(default=1, editable=False, primary_key=True, serialize=False)),
            ("name", models.CharField(max_length=150)),
            ("registration_number", models.CharField(blank=True, max_length=50)),
            ("address", models.TextField(blank=True)),
            ("email", models.EmailField(blank=True, max_length=254)),
            ("telephone", models.CharField(blank=True, max_length=30)),
            ("logo", models.ImageField(blank=True, upload_to="company/")),
            ("currency", models.CharField(default="XCD", max_length=3)),
            ("timezone", models.CharField(default="America/St_Lucia", max_length=64)),
        ], options={"verbose_name_plural": "company settings", "constraints": [models.CheckConstraint(condition=models.Q(id=1), name="single_company")]}),
        migrations.CreateModel(name="Branch", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("code", models.CharField(max_length=20, unique=True)),
            ("name", models.CharField(max_length=100)),
            ("address", models.TextField(blank=True)),
            ("telephone", models.CharField(blank=True, max_length=30)),
            ("is_active", models.BooleanField(default=True)),
        ]),
        migrations.CreateModel(name="Department", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("code", models.CharField(max_length=20, unique=True)),
            ("name", models.CharField(max_length=100)),
            ("description", models.TextField(blank=True)),
            ("is_active", models.BooleanField(default=True)),
        ]),
        migrations.CreateModel(name="BranchDepartment", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("is_active", models.BooleanField(default=True)),
            ("branch", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="organisation.branch")),
            ("department", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="organisation.department")),
        ], options={"constraints": [models.UniqueConstraint(fields=("branch", "department"), name="unique_branch_department")]}),
    ]
