from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class TravelProject(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)

    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.name

    def can_be_deleted(self) -> bool:
        return not self.places.filter(is_visited=True).exists()

    def refresh_completion(self) -> None:
        """
        If all places are visited and there is at least 1 place -> mark completed.
        If not all visited -> un-complete (на випадок якщо visited зняли).
        """
        total = self.places.count()
        if total >= 1 and self.places.filter(is_visited=False).count() == 0:
            if not self.is_completed:
                self.is_completed = True
                self.completed_at = timezone.now()
                self.save(update_fields=["is_completed", "completed_at", "updated_at"])
        else:
            if self.is_completed:
                self.is_completed = False
                self.completed_at = None
                self.save(update_fields=["is_completed", "completed_at", "updated_at"])


class ProjectPlace(models.Model):
    project = models.ForeignKey(
        TravelProject,
        on_delete=models.CASCADE,
        related_name="places",
    )

    external_id = models.PositiveIntegerField()

    title = models.CharField(max_length=512, blank=True)

    notes = models.TextField(blank=True)

    is_visited = models.BooleanField(default=False)
    visited_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["project", "external_id"],
                name="uniq_place_per_project",
            )
        ]

    def __str__(self) -> str:
        return f"{self.project_id} -> {self.external_id}"

    def clean(self):
        if self.project_id:
            qs = ProjectPlace.objects.filter(project_id=self.project_id)
            if self.pk:
                qs = qs.exclude(pk=self.pk)

            if qs.count() >= 10:
                raise ValidationError("A project cannot have more than 10 places.")

    def mark_visited(self):
        if not self.is_visited:
            self.is_visited = True
            self.visited_at = timezone.now()
