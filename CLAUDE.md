# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

GTD Task Manager - A Django-based Getting Things Done task management application. Server-rendered with HTMX for interactivity, Tailwind CSS (CDN) for styling, SQLite for storage.

**Status:** MVP Complete (Phases 1-8)

**Primary Goal:** Capture, clarify, organize, and execute tasks with minimal friction for individual knowledge workers.

**Core GTD Workflow:** Capture → Clarify → Organize → Do

## Commands

```bash
# Install dependencies (uses UV package manager)
uv sync

# Run database migrations
python manage.py migrate

# Start development server
python manage.py runserver

# Create superuser for admin access
python manage.py createsuperuser
```

## Architecture

**Stack:** Django 6.0 + HTMX 2.0.4 + Tailwind CSS (CDN) + SQLite + django-htmx

**Key architectural decisions:**
- Server-rendered templates with HTMX for partial updates (no SPA/React/Vue)
- Tailwind CSS via CDN (no build step for MVP)
- Minimal JavaScript - keyboard shortcuts and mobile menu only
- SQLite for MVP with migration path to Postgres
- Single-user initially, designed to be extensible
- No background jobs required

## Project Structure

```
GTD/
├── GTD/                      # Django project configuration
│   ├── settings.py           # App config, middleware, static files
│   ├── urls.py               # Root URL routing (includes tasks.urls)
│   ├── wsgi.py / asgi.py     # Server entry points
│   └── __init__.py
├── tasks/                    # Main Django app
│   ├── models.py             # Task and Project models
│   ├── views.py              # All view functions
│   ├── urls.py               # URL patterns (app_name='tasks')
│   ├── admin.py              # Admin configuration
│   └── migrations/           # Database migrations
├── templates/
│   ├── base.html             # Base template (nav, keyboard shortcuts, mobile menu)
│   └── tasks/
│       ├── inbox.html        # Inbox with quick-add
│       ├── clarify.html      # Clarify workflow
│       ├── next.html         # Next Actions (grouped by project)
│       ├── projects.html     # Project list
│       ├── project_detail.html
│       ├── task_detail.html
│       ├── waiting.html
│       ├── someday.html
│       ├── completed.html
│       └── partials/         # HTMX partials
│           ├── task_row.html
│           ├── task_detail_content.html
│           ├── task_edit_form.html
│           ├── clarify_content.html
│           ├── project_card.html
│           ├── project_header.html
│           ├── project_edit_form.html
│           └── project_create_form.html
├── static/css/               # Custom CSS (currently empty, using Tailwind CDN)
├── db.sqlite3                # SQLite database
├── manage.py
├── pyproject.toml            # Dependencies: django, django-htmx
└── uv.lock
```

## Data Models

### Task (`tasks/models.py`)
```python
class Task(models.Model):
    class State(models.TextChoices):
        INBOX = 'inbox'
        NEXT = 'next'
        WAITING = 'waiting'
        SOMEDAY = 'someday'
        REFERENCE = 'reference'
        DONE = 'done'

    title = CharField(max_length=500)
    description = TextField(blank=True)
    state = CharField(choices=State.choices, default=State.INBOX)
    project = ForeignKey(Project, null=True, blank=True, on_delete=SET_NULL)
    due_date = DateField(null=True, blank=True)
    waiting_for = CharField(max_length=200, blank=True)
    source_url = URLField(max_length=2000, blank=True)
    created_at = DateTimeField(auto_now_add=True)
    completed_at = DateTimeField(null=True, blank=True)
```

### Project (`tasks/models.py`)
```python
class Project(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'active'
        ON_HOLD = 'on_hold'
        DONE = 'done'

    name = CharField(max_length=200)
    description = TextField(blank=True)
    status = CharField(choices=Status.choices, default=Status.ACTIVE)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

## URL Routes (`tasks/urls.py`)

| URL | View | Name | Description |
|-----|------|------|-------------|
| `/` | inbox | `inbox` | Inbox list with quick-add |
| `/inbox/add/` | inbox_add | `inbox_add` | HTMX: Add task to inbox |
| `/clarify/` | clarify | `clarify` | Clarify workflow |
| `/clarify/content/` | clarify_content | `clarify_content` | HTMX: Next clarify item |
| `/clarify/<id>/decide/` | clarify_decide | `clarify_decide` | HTMX: Process decision |
| `/clarify/<id>/to-project/` | clarify_to_project | `clarify_to_project` | HTMX: Convert to project |
| `/task/<id>/` | task_detail | `task_detail` | Task detail page |
| `/task/<id>/partial/` | task_detail_partial | `task_detail_partial` | HTMX: Task detail content |
| `/task/<id>/edit/` | task_edit | `task_edit` | HTMX: Edit form / save |
| `/task/<id>/delete/` | task_delete | `task_delete` | HTMX: Delete task |
| `/task/<id>/complete/` | task_complete | `task_complete` | HTMX: Mark complete |
| `/next/` | next_actions | `next` | Next Actions list |
| `/projects/` | projects | `projects` | Project list |
| `/projects/create/` | project_create | `project_create` | HTMX: Create project |
| `/projects/<id>/` | project_detail | `project_detail` | Project detail |
| `/projects/<id>/edit/` | project_edit | `project_edit` | HTMX: Edit project |
| `/projects/<id>/delete/` | project_delete | `project_delete` | HTMX: Delete project |
| `/projects/<id>/add-task/` | project_add_task | `project_add_task` | HTMX: Add task to project |
| `/waiting/` | waiting | `waiting` | Waiting For list |
| `/someday/` | someday | `someday` | Someday/Maybe list |
| `/completed/` | completed | `completed` | Completed archive |

## Keyboard Shortcuts (in `base.html`)

| Key | Action |
|-----|--------|
| `i` | Go to Inbox |
| `c` | Go to Clarify |
| `n` | Go to Next Actions |
| `p` | Go to Projects |
| `w` | Go to Waiting For |
| `s` | Go to Someday/Maybe |
| `a` | Focus quick-add input |
| `?` | Show shortcuts modal |
| `Esc` | Close modals, blur inputs |

## HTMX Patterns Used

- `hx-post` / `hx-get` for AJAX requests
- `hx-target` + `hx-swap` for partial updates
- `hx-vals` for sending additional data
- `hx-confirm` for delete confirmations
- `hx-on::after-request` for post-submit actions (form reset, focus)
- `hx-headers` with CSRF token in body tag
- `request.htmx` check in views to return partials vs full pages

## Implemented Features (MVP)

### Capture (Phase 3)
- Quick-add form on inbox (autofocus, Enter to submit)
- Tasks appear instantly via HTMX (no page reload)
- Form clears and refocuses after submit

### Clarify (Phase 5)
- Shows oldest inbox item first
- Inline edit title/description/due date/project before deciding
- Decision buttons: Next Action, Already Done, Waiting For, Someday, Reference
- "Convert to Project" creates project from task
- Delete with confirmation
- Auto-advances to next item via HTMX
- "Inbox Zero" celebration when done

### Task Management (Phase 4)
- Task detail page with all fields
- Inline editing via HTMX
- State badges with colors
- Quick complete from any list
- Delete with confirmation
- Due date quick buttons (Today, Tomorrow, +1 Week)

### Projects (Phase 6)
- Project list grouped by status (Active, On Hold, Done)
- Inline create project form
- Project detail with task list
- Add tasks directly to project
- Edit project name/description/status
- Delete project (tasks become unassigned)

### List Views (Phase 7)
- **Next Actions**: Grouped by Overdue, Due Today, By Project, No Project
- **Waiting For**: Shows waiting_for field, "Activate" button to move to Next
- **Someday/Maybe**: "Activate" button to move to Next
- **Completed**: Read-only archive, last 100 tasks

### Polish (Phase 8)
- Keyboard shortcuts for navigation
- Shortcuts modal (`?` to show)
- Mobile-responsive sidebar (hamburger menu)
- HTMX loading states (opacity change)
- Focus-visible outlines for accessibility
- Due date quick buttons

## UX Principles

- **Default to capture** - Inbox is home, lowest friction to add
- **One decision per screen** - Clarify workflow is linear
- **Avoid configuration** - Sensible defaults, no settings sprawl
- **Lists over dashboards** - No charts, just actionable lists
- **Text first, keyboard-friendly** - Full keyboard navigation
- **Page loads under 200ms** - HTMX partials, no full reloads

## Future Features (Post-MVP)

### v1.1 - Tags & Contexts
- Tag model with M2M relationship to Task
- Filter views by tag
- Quick tag assignment in clarify/edit

### v1.2 - Search & Filters
- Full-text search across tasks
- Filter by state, project, date range
- Search keyboard shortcut (`/`)

### v1.3 - Recurring Tasks
- Recurrence rules on tasks
- Auto-create next instance on completion

### v1.4 - Multi-user
- Django auth integration
- User-scoped data (ForeignKey to User)
- Login/logout flow

### Future Considerations
- Replace SQLite with Postgres
- Calendar/tickler view
- Activity log
- API access
- File attachments
- Email capture
