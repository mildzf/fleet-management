from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    employee_number = models.CharField(max_length=30, unique=True, null=True, blank=True)
    telephone = models.CharField(max_length=30, blank=True)
    must_change_password = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        self.employee_number = self.employee_number or None
        super().save(*args, **kwargs)
