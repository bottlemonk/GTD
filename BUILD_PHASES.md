# GTD Task Manager - Build Phases

This document breaks down the MVP build into logical, incremental phases. Each phase delivers working functionality that can be tested before proceeding.

---

## Phase 1: Project Foundation

**Goal:** Django project skeleton with Tailwind CSS and HTMX configured.

### Tasks
1. Initialize Django project structure
   - Create `GTD` project with `python manage.py startproject GTD .`
   - Create `tasks` app with `python manage.py startapp tasks`
   - Configure settings.py (installed apps, templates, static files)

2. Set up Tailwind CSS
   - Install django-tailwind or configure standalone Tailwind
   - Create base stylesheet with minimal utility classes
   - Verify hot reload works

3. Set up HTMX
   - Add HTMX via CDN or static file
   - Configure Django for HTMX (django-htmx middleware)
   - Test basic hx-get/hx-post functionality

4. Create base template
   - `templates/base.html` with navigation shell
   - Include HTMX and Tailwind
   - Sidebar navigation for all views (Inbox, Next, Projects, etc.)

### Deliverable
Running Django app with styled navigation shell, all links return placeholder pages.

---

## Phase 2: Data Models & Admin

**Goal:** Database schema implemented with Django admin for data management.

### Tasks
1. Define Task model
   - All fields per CLAUDE.md data model
   - State choices: Inbox, Next, Waiting, Someday, Reference, Done
   - Timestamps with auto_now_add/auto_now

2. Define Project model
   - Name, description, status fields
   - Status choices: active, on_hold, done

3. Create and run migrations
   - `python manage.py makemigrations`
   - `python manage.py migrate`

4. Register models in Django admin
   - TaskAdmin with list_display, list_filter, search_fields
   - ProjectAdmin with similar configuration
   - Create superuser for testing

### Deliverable
Working database with admin interface to create/edit tasks and projects manually.

---

## Phase 3: Inbox View (Capture)

**Goal:** Functional inbox page where users can quickly capture tasks.

### Tasks
1. Create Inbox view
   - List all tasks with state='Inbox'
   - Order by created_at descending (newest first)

2. Build inbox template
   - Quick-add form at top (title only, auto-focus)
   - Task list below with title and created date
   - Clean, minimal styling

3. HTMX quick-add
   - Form submits via hx-post
   - New task appends to list without page reload
   - Form clears and refocuses after submit

4. Keyboard optimization
   - Enter to submit
   - Auto-focus on page load

### Deliverable
Users can rapidly capture thoughts to inbox with <3 second interaction time.

---

## Phase 4: Task Detail & Edit

**Goal:** View and edit individual tasks with all fields.

### Tasks
1. Task detail view
   - Show all task fields
   - Edit button to switch to edit mode

2. Task edit form
   - All editable fields (title, description, state, project, due_date, etc.)
   - Project dropdown populated from active projects
   - State dropdown with all options

3. HTMX inline editing
   - Edit form loads in place via hx-get
   - Save updates via hx-post, returns to detail view
   - Cancel returns to detail without saving

4. Delete task
   - Confirmation before delete
   - HTMX removes from DOM

### Deliverable
Full CRUD for tasks with inline editing.

---

## Phase 5: Clarify Workflow

**Goal:** Guided flow to process inbox items one at a time.

### Tasks
1. Clarify view
   - Shows oldest inbox item
   - Full task detail with decision buttons

2. Decision actions
   - "Next Action" - sets state to Next
   - "Someday/Maybe" - sets state to Someday
   - "Reference" - sets state to Reference
   - "Waiting For" - prompts for waiting_for field, sets state to Waiting
   - "Create Project" - converts to project (see Phase 6)
   - "Delete" - removes task

3. Auto-advance
   - After decision, automatically shows next inbox item
   - When inbox empty, shows success message

4. Quick edit during clarify
   - Can edit title/description before deciding
   - Can assign to existing project
   - Can set due date

### Deliverable
Users can process inbox in linear flow, making one decision per item.

---

## Phase 6: Projects

**Goal:** Project management with associated tasks.

### Tasks
1. Project list view
   - Show all projects grouped by status
   - Active projects first, then on_hold, then done
   - Task count per project

2. Project detail view
   - Project info (name, description, status)
   - List of tasks belonging to project
   - Add task directly to project

3. Create project
   - From projects page
   - From clarify workflow (converts inbox item to project)

4. Project status management
   - Mark project on_hold
   - Mark project done (prompts about remaining tasks)

### Deliverable
Full project CRUD with task association.

---

## Phase 7: List Views (Next, Waiting, Someday, Completed)

**Goal:** All GTD list views functional.

### Tasks
1. Next Actions view (`/next/`)
   - Tasks with state='Next'
   - Grouped by project (or "No Project")
   - Due dates visible, overdue highlighted

2. Waiting For view (`/waiting/`)
   - Tasks with state='Waiting'
   - Shows waiting_for field prominently
   - Quick action to convert to Next

3. Someday/Maybe view (`/someday/`)
   - Tasks with state='Someday'
   - Quick action to activate (move to Next)

4. Completed view (`/completed/`)
   - Tasks with state='Done'
   - Read-only, for reference
   - Shows completed_at date

5. Quick complete action
   - Checkbox or button on any task to mark done
   - Works from any list view via HTMX

### Deliverable
All GTD views populated and functional with quick actions.

---

## Phase 8: Polish & UX

**Goal:** Refine interactions and visual design.

### Tasks
1. Keyboard shortcuts
   - `n` - new task (focus quick-add)
   - `c` - go to clarify
   - Navigation shortcuts for views

2. Due date handling
   - Today/Tomorrow quick buttons
   - Overdue visual indicator
   - Due today section on Next Actions

3. Empty states
   - Friendly messages when lists are empty
   - Guidance for new users

4. Loading states
   - HTMX loading indicators
   - Disable buttons during submission

5. Visual refinement
   - Consistent spacing and typography
   - Focus states for accessibility
   - Mobile-responsive basics (not full optimization)

### Deliverable
Polished, professional-feeling application ready for daily use.

---

## Phase Summary

| Phase | Focus | Key Outcome |
|-------|-------|-------------|
| 1 | Foundation | Project running with navigation |
| 2 | Data | Models and admin working |
| 3 | Capture | Quick inbox entry |
| 4 | Edit | Full task CRUD |
| 5 | Clarify | Process inbox linearly |
| 6 | Projects | Group tasks into projects |
| 7 | Views | All GTD lists functional |
| 8 | Polish | Keyboard shortcuts, visual refinement |

---

## Post-MVP Phases (Future)

### Phase 9: Tags/Contexts (v1.1)
- Tag model and M2M relationship
- Filter views by tag
- Quick tag assignment

### Phase 10: Search
- Full-text search across tasks
- Filter by state, project, date range

### Phase 11: Multi-user
- Django auth integration
- User-scoped data
- Login/logout flow