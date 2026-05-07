from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Task(models.Model):
    task = models.CharField(max_length=255)
    due_date = models.DateField(null=True, blank=True)

    PRIORITY_CHOICES = [
        ('High', 'High'),
        ('Medium', 'Medium'),
        ('Low', 'Low'),
    ]

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='Medium'
    )

    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return self.task

    # 📌 Reusable today helper
    def _today(self):
        return timezone.now().date()

    # ⏳ Days Left Logic
    def get_days_left(self):
        if not self.due_date:
            return "No due date"

        today = self._today()
        diff = (self.due_date - today).days

        if diff > 0:
            return f"{diff} day{'s' if diff != 1 else ''} left"
        elif diff == 0:
            return "24 hours left"
        else:
            return f"Overdue by {abs(diff)} day{'s' if abs(diff) != 1 else ''}"

    # 🚦 Status Helpers
    @property
    def is_overdue(self):
        return self.due_date and self.due_date < self._today()

    @property
    def is_due_today(self):
        return self.due_date and self.due_date == self._today()

    @property
    def is_upcoming(self):
        return self.due_date and self.due_date > self._today()

    class Meta:
        ordering = ['-id']