from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'get_full_name', 'perfil', 'matricula', 'is_active')
    list_filter = ('perfil', 'is_active', 'is_staff')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'matricula', 'cpf')
    ordering = ('first_name', 'last_name')

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Perfil EduManager', {
            'fields': ('perfil', 'cpf', 'telefone', 'data_nascimento', 'matricula'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Perfil EduManager', {
            'fields': ('perfil', 'first_name', 'last_name', 'email', 'matricula'),
        }),
    )
