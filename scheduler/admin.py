from django.contrib import admin
from .models import Subject, Teacher, Division, DivisionSubject, GenerationRun, TimetableEntry


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'hours_per_week', 'color']


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['name']
    filter_horizontal = ['subjects']


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ['name', 'grade']


@admin.register(DivisionSubject)
class DivisionSubjectAdmin(admin.ModelAdmin):
    list_display = ['division', 'subject', 'teacher', 'hours_per_week']


@admin.register(GenerationRun)
class GenerationRunAdmin(admin.ModelAdmin):
    list_display = ['pk', 'status', 'days_per_week', 'periods_per_day', 'generated_at']
    readonly_fields = ['generated_at']


@admin.register(TimetableEntry)
class TimetableEntryAdmin(admin.ModelAdmin):
    list_display = ['run', 'division', 'subject', 'teacher', 'day', 'period']
    list_filter = ['run', 'day']
