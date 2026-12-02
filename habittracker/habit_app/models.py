from django.db import models
from django.contrib.auth.models import User


class Habit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField()
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    habit_time = models.TimeField()
    completed_count = models.IntegerField(default=0)
    last_completed_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.name


class LoginDay(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()

    class Meta:
        unique_together = ("user", "date")

    def __str__(self):
        return f"{self.user.username} - {self.date}"


class HabitHistory(models.Model):
    STATUS_CHOICES = [
        ("completed", "Completed"),
        ("missed", "Missed"),
        ("skipped", "Skipped"),
    ]

    habit = models.ForeignKey(Habit, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)

    class Meta:
        unique_together = ("habit", "date")

    def __str__(self):
        return f"{self.habit.name} - {self.date} - {self.status}"


class HabitTarget(models.Model):
    habit = models.OneToOneField(Habit, on_delete=models.CASCADE)
    start_value = models.FloatField(null=True, blank=True)
    current_value = models.FloatField()
    target_value = models.FloatField()
    completed_targets = models.IntegerField(default=0)
    target_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.habit.name} - {self.current_value}/{self.target_value}"
