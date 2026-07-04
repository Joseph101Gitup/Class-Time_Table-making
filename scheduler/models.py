from django.db import models
import json


DAYS_OF_WEEK = [
    ('MON', 'Monday'),
    ('TUE', 'Tuesday'),
    ('WED', 'Wednesday'),
    ('THU', 'Thursday'),
    ('FRI', 'Friday'),
    ('SAT', 'Saturday'),
]


class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, blank=True)
    hours_per_week = models.PositiveIntegerField(default=5)
    color = models.CharField(max_length=7, default='#6366f1')  # Hex color for UI

    def __str__(self):
        return f"{self.name} ({self.code})" if self.code else self.name

    class Meta:
        ordering = ['name']


class Teacher(models.Model):
    name = models.CharField(max_length=100)
    subjects = models.ManyToManyField(Subject, related_name='teachers')
    # free_hours stored as JSON: {"MON": [1, 3], "WED": [2, 4, 5]}
    free_hours_json = models.TextField(default='{}', blank=True)

    def __str__(self):
        return self.name

    def get_free_hours(self):
        try:
            return json.loads(self.free_hours_json)
        except (json.JSONDecodeError, TypeError):
            return {}

    def set_free_hours(self, data: dict):
        self.free_hours_json = json.dumps(data)

    def is_free(self, day: str, period: int) -> bool:
        fh = self.get_free_hours()
        return period in fh.get(day, [])

    class Meta:
        ordering = ['name']


class Division(models.Model):
    name = models.CharField(max_length=50)  # e.g. "10-A"
    grade = models.CharField(max_length=20)  # e.g. "Grade 10"
    subjects = models.ManyToManyField(Subject, through='DivisionSubject')

    def __str__(self):
        return f"{self.grade} - {self.name}"

    class Meta:
        ordering = ['grade', 'name']


class DivisionSubject(models.Model):
    """Links a subject to a division with a specific teacher assignment."""
    division = models.ForeignKey(Division, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True)
    hours_per_week = models.PositiveIntegerField(default=0)  # 0 = use subject default

    def __str__(self):
        return f"{self.division} — {self.subject} ({self.teacher})"

    class Meta:
        unique_together = ('division', 'subject')


class GenerationRun(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]
    days_per_week = models.PositiveIntegerField(default=5)
    periods_per_day = models.PositiveIntegerField(default=6)
    selected_days = models.CharField(max_length=200, default='MON,TUE,WED,THU,FRI')
    generated_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    def get_days_list(self):
        return [d.strip() for d in self.selected_days.split(',') if d.strip()]

    def __str__(self):
        return f"Run #{self.pk} — {self.status} ({self.generated_at.strftime('%Y-%m-%d %H:%M')})"

    class Meta:
        ordering = ['-generated_at']


class TimetableEntry(models.Model):
    run = models.ForeignKey(GenerationRun, on_delete=models.CASCADE, related_name='entries')
    division = models.ForeignKey(Division, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    day = models.CharField(max_length=3, choices=DAYS_OF_WEEK)
    period = models.PositiveIntegerField()

    class Meta:
        unique_together = [
            ('run', 'teacher', 'day', 'period'),      # Teacher can't be in two places
            ('run', 'division', 'day', 'period'),     # Division can't have two classes
        ]

    def __str__(self):
        return f"{self.division} | {self.day} P{self.period} | {self.subject} ({self.teacher})"
