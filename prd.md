# Product Requirements Document (PRD)  
**Product:** Simple GTD Task Manager  
**Version:** 1.0 (MVP)  
**Status:** Initial Design  
**Audience:** Individual knowledge workers  
**Primary Goal:** Capture, clarify, organize, and execute tasks with minimal friction

---

## 1. Problem Statement

Many GTD tools are either:
- Overly complex and expensive, or
- Too simplistic to support real GTD workflows

Users want a **fast, distraction-free system** that:
- Makes capture effortless
- Encourages regular clarification
- Surfaces the right tasks at the right time
- Does not require constant maintenance

---

## 2. Goals & Non-Goals

### Goals
- Support core GTD workflow: **Capture → Clarify → Organize → Do**
- Extremely low interaction cost (few clicks, fast load)
- Server-rendered, reliable, and easy to deploy
- Simple schema that can evolve without rework

### Non-Goals (for v1)
- Collaboration or sharing
- Mobile-native apps
- Complex automation (AI, rules engines)
- Advanced reporting or analytics

---

## 3. Target User

- Individual professional or knowledge worker
- Comfortable with web apps
- Wants control and clarity, not gamification
- Values speed and simplicity over customization

---

## 4. Core User Stories (MVP)

### Capture
- As a user, I can quickly add an item to my inbox
- I can capture:
  - Plain text
  - A web link
- I can add items without categorizing them

### Clarify
- As a user, I can review inbox items one by one
- I can decide:
  - Is this actionable?
  - Is it a single action or a project?
- I can convert inbox items into:
  - Next actions
  - Projects
  - Someday/Maybe
  - Reference

### Organize
- As a user, I can:
  - Assign tasks to a project
  - Add optional due dates
  - Add contexts/tags
- I can mark items as “Waiting For”

### Do
- As a user, I can:
  - View my Next Actions
  - Filter by context
  - See tasks due today or overdue
- I can complete tasks quickly

---

## 5. Functional Requirements

### Task Management
- Create, update, complete, archive tasks
- Task states:
  - Inbox
  - Next
  - Waiting
  - Someday
  - Reference
  - Done
- Optional attributes:
  - Due date
  - Notes
  - Contexts/tags
  - Source URL

### Projects
- Projects are collections of tasks
- Projects have:
  - Name
  - Optional description
  - Status (active, on hold, done)

### Inbox
- Default landing view
- Optimized for keyboard and speed
- Items must be clarified or archived

### Views (Server-rendered)
- Inbox
- Next Actions
- Projects
- Waiting For
- Someday / Maybe
- Completed (read-only)

---

## 6. Non-Functional Requirements

### Performance
- Page loads under 200ms locally
- HTMX used to avoid full page reloads

### Simplicity
- No client-side framework
- Minimal JavaScript
- Predictable UI patterns

### Reliability
- SQLite for v1
- No background jobs required

### Accessibility
- Keyboard-friendly
- Semantic HTML
- Reasonable contrast defaults

---

## 7. Technical Architecture

### Backend
- **Django**
  - Django Templates
  - Django ORM
  - Django Auth (single user to start, extensible)

### Database
- **SQLite**
  - Single-user, file-based
  - Designed to migrate to Postgres later

### Frontend
- **HTMX**
  - Inline actions (add, complete, move tasks)
  - Partial updates for task lists
- **Tailwind CSS**
  - Utility-first styling
  - Minimal visual hierarchy
  - No design system abstraction initially

---

## 8. Data Model (Initial)

### Task
- id
- title
- description
- state
- project_id (nullable)
- due_date (nullable)
- waiting_for (nullable)
- source_url (nullable)
- created_at
- completed_at

### Project
- id
- name
- description
- status

### Tag (optional v1.1)
- id
- name

---

## 9. UX Principles

- Default to capture
- One decision per screen
- Avoid configuration
- Lists over dashboards
- Text first, visuals second

---

## 10. MVP Scope Summary

### Included
- Inbox
- Tasks
- Projects
- Next Actions
- Due dates
- Completion flow
- HTMX partial updates

### Excluded (Post-MVP)
- Recurring tasks
- File uploads
- Mobile optimization
- Sharing
- API access

---

## 11. Future Expansion (Intentional Hooks)

- Replace SQLite with Postgres
- Add users and RLS
- Recurring tasks
- Calendar/tickler view
- Activity log
- Search

---

## 12. Success Criteria

- User can empty inbox daily
- Task creation takes <3 seconds
- Clarifying an item takes <10 seconds
- User trusts the system enough to stop keeping tasks elsewhere
