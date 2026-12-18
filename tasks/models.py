from django.db import models


class Todo(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Open tasks first, then newest first. "-pk" breaks ties so the
        # order is stable. The list view relies on this default ordering.
        ordering = ["completed", "-created_at", "-pk"]

    def __str__(self):
        return self.title
