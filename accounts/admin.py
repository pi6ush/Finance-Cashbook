from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser
from django.utils.translation import gettext_lazy as _

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'is_staff', 'is_finance_user']
    fieldsets = UserAdmin.fieldsets + (
        (_('Finance Role'), {'fields': ('is_finance_user',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (_('Finance Role'), {'fields': ('is_finance_user',)}),
    )

admin.site.register(CustomUser, CustomUserAdmin)