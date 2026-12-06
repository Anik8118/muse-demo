from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'priority', 'completed', 'due_date', 'created_at')
    list_filter = ('completed', 'priority', 'due_date')
    search_fields = ('title', 'description')
    list_editable = ('completed',)
    ordering = ('completed', '-created_at')
