from django.contrib import admin
from users.models import Users

# Register your models here.


@admin.register(Users)
class UserAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "username", "role"]
    search_fields = ["name", "email", "username"]
    list_filter = ["role"]
