from django.db import models


class Project(models.Model):
    """A project is a collection of related tasks."""

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        ON_HOLD = 'on_hold', 'On Hold'
        DONE = 'done', 'Done'

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Task(models.Model):
    """A single actionable item in the GTD system."""

    class State(models.TextChoices):
        INBOX = 'inbox', 'Inbox'
        NEXT = 'next', 'Next Action'
        WAITING = 'waiting', 'Waiting For'
        SOMEDAY = 'someday', 'Someday/Maybe'
        REFERENCE = 'reference', 'Reference'
        DONE = 'done', 'Done'

    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    state = models.CharField(
        max_length=20,
        choices=State.choices,
        default=State.INBOX,
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tasks',
    )
    due_date = models.DateField(null=True, blank=True)
    waiting_for = models.CharField(max_length=200, blank=True)
    source_url = models.URLField(max_length=2000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
