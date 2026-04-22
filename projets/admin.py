from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Project, Application


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Rôle & Profil', {'fields': ('role', 'bio')}),
    )


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'teacher', 'domain', 'status', 'max_students', 'created_at')
    list_filter = ('status', 'domain')
    search_fields = ('title', 'description')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'project', 'status', 'applied_at', 'reviewed_at')
    list_filter = ('status',)
