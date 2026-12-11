from django.db import models


class CompanySettings(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    name = models.CharField(max_length=150)
    registration_number = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    telephone = models.CharField(max_length=30, blank=True)
    logo = models.ImageField(upload_to="company/", blank=True)
    currency = models.CharField(max_length=3, default="XCD")
    timezone = models.CharField(max_length=64, default="America/St_Lucia")

    class Meta:
        verbose_name_plural = "company settings"
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name="single_company")]

    def __str__(self):
        return self.name


class Branch(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    address = models.TextField(blank=True)
    telephone = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Department(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class BranchDepartment(models.Model):
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["branch", "department"], name="unique_branch_department")]

    def __str__(self):
        return f"{self.branch} / {self.department}"


from .policies import OperationalPolicy  # noqa: E402,F401
