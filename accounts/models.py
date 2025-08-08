from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    # Optional: You can add a role field
    is_finance_user = models.BooleanField(default=False)

    def __str__(self):
        return self.username