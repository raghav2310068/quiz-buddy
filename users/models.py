from django.db import models
from django.core.validators import RegexValidator, MinLengthValidator

# Create your models here.


class Users(models.Model):
    Role_CHOICES = [
        ("admin", "Admin"),
        ("player", "Player"),
    ]

    name = models.CharField(max_length=50, null=False)
    email = models.EmailField(max_length=100, null=False)
    username = models.CharField(
        max_length=50, unique=True, null=False, validators=[MinLengthValidator(5)]
    )
    password = models.CharField(
        max_length=128,
        validators=[
            MinLengthValidator(8),
            RegexValidator(
                "^(?=.*?[A-Z])(?=.*?[a-z])(?=.*?[0-9])(?=.*?[#?!@$%^&*-]).{8,}$"
            ),
        ],
    )
    role = models.CharField(
        choices=Role_CHOICES,
    )

    def __str__(self):
        return self.username
