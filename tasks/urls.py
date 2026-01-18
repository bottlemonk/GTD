from django.urls import path

from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.inbox, name='inbox'),
    path('inbox/add/', views.inbox_add, name='inbox_add'),
    path('clarify/', views.clarify, name='clarify'),
    path('clarify/content/', views.clarify_content, name='clarify_content'),
    path('clarify/<int:task_id>/decide/', views.clarify_decide, name='clarify_decide'),
    path('clarify/<int:task_id>/to-project/', views.clarify_to_project, name='clarify_to_project'),
    path('task/<int:task_id>/', views.task_detail, name='task_detail'),
    path('task/<int:task_id>/partial/', views.task_detail_partial, name='task_detail_partial'),
    path('task/<int:task_id>/edit/', views.task_edit, name='task_edit'),
    path('task/<int:task_id>/delete/', views.task_delete, name='task_delete'),
    path('task/<int:task_id>/complete/', views.task_complete, name='task_complete'),
    path('next/', views.next_actions, name='next'),
    path('projects/', views.projects, name='projects'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/<int:project_id>/', views.project_detail, name='project_detail'),
    path('projects/<int:project_id>/edit/', views.project_edit, name='project_edit'),
    path('projects/<int:project_id>/delete/', views.project_delete, name='project_delete'),
    path('projects/<int:project_id>/add-task/', views.project_add_task, name='project_add_task'),
    path('waiting/', views.waiting, name='waiting'),
    path('someday/', views.someday, name='someday'),
    path('completed/', views.completed, name='completed'),
]
