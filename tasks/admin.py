from django.contrib import admin

from .models import Project, Task


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'task_count', 'created_at']
    list_filter = ['status']
    search_fields = ['name', 'description']
    ordering = ['name']

    @admin.display(description='Tasks')
    def task_count(self, obj):
        return obj.tasks.count()


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'state', 'project', 'due_date', 'created_at']
    list_filter = ['state', 'project', 'due_date']
    search_fields = ['title', 'description', 'waiting_for']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['project']
