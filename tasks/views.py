from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .models import Project, Task


def inbox(request):
    """Inbox view - default landing page for quick capture."""
    tasks = Task.objects.filter(state=Task.State.INBOX)
    return render(request, 'tasks/inbox.html', {
        'tasks': tasks,
        'today': timezone.now().date(),
    })


@require_POST
def inbox_add(request):
    """HTMX endpoint to add a new task to inbox."""
    title = request.POST.get('title', '').strip()
    if title:
        task = Task.objects.create(title=title, state=Task.State.INBOX)
        return render(request, 'tasks/partials/task_row.html', {
            'task': task,
            'today': timezone.now().date(),
        })
    return HttpResponse(status=204)


def clarify(request):
    """Clarify view - process inbox items one at a time."""
    task = Task.objects.filter(state=Task.State.INBOX).order_by('created_at').first()
    projects = Project.objects.filter(status=Project.Status.ACTIVE)
    inbox_count = Task.objects.filter(state=Task.State.INBOX).count()

    return render(request, 'tasks/clarify.html', {
        'task': task,
        'projects': projects,
        'inbox_count': inbox_count,
    })


def clarify_content(request):
    """HTMX partial for clarify content - shows next inbox item."""
    task = Task.objects.filter(state=Task.State.INBOX).order_by('created_at').first()
    projects = Project.objects.filter(status=Project.Status.ACTIVE)
    inbox_count = Task.objects.filter(state=Task.State.INBOX).count()

    return render(request, 'tasks/partials/clarify_content.html', {
        'task': task,
        'projects': projects,
        'inbox_count': inbox_count,
    })


@require_POST
def clarify_decide(request, task_id):
    """Process a clarify decision for a task."""
    task = get_object_or_404(Task, id=task_id)
    decision = request.POST.get('decision')

    # Update task based on decision
    if decision == 'next':
        task.state = Task.State.NEXT
    elif decision == 'someday':
        task.state = Task.State.SOMEDAY
    elif decision == 'reference':
        task.state = Task.State.REFERENCE
    elif decision == 'waiting':
        task.state = Task.State.WAITING
        task.waiting_for = request.POST.get('waiting_for', '').strip()
    elif decision == 'done':
        task.state = Task.State.DONE
        task.completed_at = timezone.now()
    elif decision == 'delete':
        task.delete()
        # Return next item
        return clarify_content(request)

    # Handle optional fields from quick edit
    if request.POST.get('title'):
        task.title = request.POST.get('title').strip()
    if request.POST.get('description'):
        task.description = request.POST.get('description').strip()
    if request.POST.get('due_date'):
        task.due_date = request.POST.get('due_date')
    if request.POST.get('project'):
        task.project = Project.objects.filter(id=request.POST.get('project')).first()

    task.save()

    # Return next inbox item via HTMX
    if request.htmx:
        return clarify_content(request)
    return redirect('tasks:clarify')


@require_POST
def clarify_to_project(request, task_id):
    """Convert an inbox item to a new project."""
    task = get_object_or_404(Task, id=task_id)

    # Create project from task
    project = Project.objects.create(
        name=task.title,
        description=task.description,
    )

    # Delete the original task (it's now a project)
    task.delete()

    if request.htmx:
        return clarify_content(request)
    return redirect('tasks:clarify')


def task_detail(request, task_id):
    """Task detail view - shows all task fields."""
    task = get_object_or_404(Task, id=task_id)
    return render(request, 'tasks/task_detail.html', {'task': task})


def task_detail_partial(request, task_id):
    """HTMX partial for task detail content."""
    task = get_object_or_404(Task, id=task_id)
    return render(request, 'tasks/partials/task_detail_content.html', {'task': task})


@require_http_methods(['GET', 'POST'])
def task_edit(request, task_id):
    """Task edit view - edit form for all fields."""
    task = get_object_or_404(Task, id=task_id)
    projects = Project.objects.filter(status=Project.Status.ACTIVE)

    if request.method == 'POST':
        task.title = request.POST.get('title', '').strip() or task.title
        task.description = request.POST.get('description', '').strip()
        task.state = request.POST.get('state', task.state)
        task.due_date = request.POST.get('due_date') or None
        task.waiting_for = request.POST.get('waiting_for', '').strip()
        task.source_url = request.POST.get('source_url', '').strip()

        project_id = request.POST.get('project')
        task.project = Project.objects.filter(id=project_id).first() if project_id else None

        # Set completed_at when marking as done
        if task.state == Task.State.DONE and not task.completed_at:
            task.completed_at = timezone.now()
        elif task.state != Task.State.DONE:
            task.completed_at = None

        task.save()

        # Return partial for HTMX, redirect for regular request
        if request.htmx:
            # If this is a list action (state change from list view), return empty to remove from list
            if request.headers.get('HX-Trigger-Name') == 'state':
                return HttpResponse('')
            return render(request, 'tasks/partials/task_detail_content.html', {'task': task})
        return render(request, 'tasks/task_detail.html', {'task': task})

    return render(request, 'tasks/partials/task_edit_form.html', {
        'task': task,
        'projects': projects,
        'states': Task.State.choices,
    })


@require_POST
def task_delete(request, task_id):
    """Delete a task."""
    task = get_object_or_404(Task, id=task_id)
    task.delete()

    if request.htmx:
        return HttpResponse(status=200)
    return render(request, 'tasks/inbox.html')


@require_POST
def task_complete(request, task_id):
    """Quick complete a task from any list."""
    task = get_object_or_404(Task, id=task_id)
    task.state = Task.State.DONE
    task.completed_at = timezone.now()
    task.save()

    if request.htmx:
        # Return empty string so task disappears from list
        return HttpResponse('')
    return render(request, 'tasks/inbox.html')


def next_actions(request):
    """Next Actions view - tasks ready to be done, grouped by project."""
    today = timezone.now().date()

    # Get all next actions
    tasks = Task.objects.filter(state=Task.State.NEXT).select_related('project')

    # Split into due today/overdue and others
    due_today = []
    overdue = []
    by_project = {}
    no_project = []

    for task in tasks:
        if task.due_date:
            if task.due_date < today:
                overdue.append(task)
                continue
            elif task.due_date == today:
                due_today.append(task)
                continue

        if task.project:
            if task.project.id not in by_project:
                by_project[task.project.id] = {'project': task.project, 'tasks': []}
            by_project[task.project.id]['tasks'].append(task)
        else:
            no_project.append(task)

    return render(request, 'tasks/next.html', {
        'overdue': overdue,
        'due_today': due_today,
        'by_project': by_project.values(),
        'no_project': no_project,
        'today': today,
    })


def projects(request):
    """Projects view - list of all projects grouped by status."""
    active_projects = Project.objects.filter(status=Project.Status.ACTIVE).prefetch_related('tasks')
    on_hold_projects = Project.objects.filter(status=Project.Status.ON_HOLD).prefetch_related('tasks')
    done_projects = Project.objects.filter(status=Project.Status.DONE).prefetch_related('tasks')

    return render(request, 'tasks/projects.html', {
        'active_projects': active_projects,
        'on_hold_projects': on_hold_projects,
        'done_projects': done_projects,
    })


@require_http_methods(['GET', 'POST'])
def project_create(request):
    """Create a new project."""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if name:
            project = Project.objects.create(name=name, description=description)
            if request.htmx:
                return render(request, 'tasks/partials/project_card.html', {'project': project})
            return redirect('tasks:project_detail', project_id=project.id)

    return render(request, 'tasks/partials/project_create_form.html')


def project_detail(request, project_id):
    """Project detail view with associated tasks."""
    project = get_object_or_404(Project, id=project_id)
    tasks = project.tasks.exclude(state=Task.State.DONE)
    completed_tasks = project.tasks.filter(state=Task.State.DONE)

    return render(request, 'tasks/project_detail.html', {
        'project': project,
        'tasks': tasks,
        'completed_tasks': completed_tasks,
        'today': timezone.now().date(),
    })


@require_http_methods(['GET', 'POST'])
def project_edit(request, project_id):
    """Edit a project."""
    project = get_object_or_404(Project, id=project_id)

    if request.method == 'POST':
        project.name = request.POST.get('name', '').strip() or project.name
        project.description = request.POST.get('description', '').strip()
        project.status = request.POST.get('status', project.status)
        project.save()

        if request.htmx:
            return render(request, 'tasks/partials/project_header.html', {'project': project})
        return redirect('tasks:project_detail', project_id=project.id)

    return render(request, 'tasks/partials/project_edit_form.html', {
        'project': project,
        'statuses': Project.Status.choices,
    })


@require_POST
def project_delete(request, project_id):
    """Delete a project (tasks become unassigned)."""
    project = get_object_or_404(Project, id=project_id)
    project.delete()

    if request.htmx:
        return HttpResponse(status=200)
    return redirect('tasks:projects')


@require_POST
def project_add_task(request, project_id):
    """Add a new task directly to a project."""
    project = get_object_or_404(Project, id=project_id)
    title = request.POST.get('title', '').strip()

    if title:
        task = Task.objects.create(
            title=title,
            state=Task.State.NEXT,
            project=project,
        )
        if request.htmx:
            return render(request, 'tasks/partials/task_row.html', {
                'task': task,
                'today': timezone.now().date(),
            })

    return HttpResponse(status=204)


def waiting(request):
    """Waiting For view - tasks blocked on others."""
    tasks = Task.objects.filter(state=Task.State.WAITING).select_related('project')
    return render(request, 'tasks/waiting.html', {
        'tasks': tasks,
        'today': timezone.now().date(),
    })


def someday(request):
    """Someday/Maybe view - future possibilities."""
    tasks = Task.objects.filter(state=Task.State.SOMEDAY).select_related('project')
    return render(request, 'tasks/someday.html', {
        'tasks': tasks,
        'today': timezone.now().date(),
    })


def completed(request):
    """Completed view - archive of done tasks."""
    tasks = Task.objects.filter(state=Task.State.DONE).order_by('-completed_at')[:100]
    return render(request, 'tasks/completed.html', {
        'tasks': tasks,
    })
