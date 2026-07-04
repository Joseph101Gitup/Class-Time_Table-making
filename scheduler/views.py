import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count

from .models import Subject, Teacher, Division, DivisionSubject, GenerationRun, TimetableEntry, DAYS_OF_WEEK
from .forms import SubjectForm, TeacherForm, DivisionForm, DivisionSubjectForm, GenerateForm
from .generator import generate_timetable, SchedulingError


# ─────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────

def home(request):
    context = {
        'teacher_count': Teacher.objects.count(),
        'subject_count': Subject.objects.count(),
        'division_count': Division.objects.count(),
        'recent_runs': GenerationRun.objects.all()[:5],
        'latest_run': GenerationRun.objects.filter(status='success').first(),
    }
    return render(request, 'scheduler/home.html', context)


# ─────────────────────────────────────────
# Subjects
# ─────────────────────────────────────────

def subject_list(request):
    subjects = Subject.objects.all()
    return render(request, 'scheduler/subject_list.html', {'subjects': subjects})


def subject_create(request):
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subject added successfully.')
            return redirect('subject_list')
    else:
        form = SubjectForm()
    return render(request, 'scheduler/subject_form.html', {'form': form, 'title': 'Add Subject'})


def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subject updated.')
            return redirect('subject_list')
    else:
        form = SubjectForm(instance=subject)
    return render(request, 'scheduler/subject_form.html', {'form': form, 'title': 'Edit Subject'})


def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Subject deleted.')
        return redirect('subject_list')
    return render(request, 'scheduler/confirm_delete.html', {'obj': subject, 'type': 'Subject'})


# ─────────────────────────────────────────
# Teachers
# ─────────────────────────────────────────

def teacher_list(request):
    teachers = Teacher.objects.prefetch_related('subjects').all()
    return render(request, 'scheduler/teacher_list.html', {'teachers': teachers})


def teacher_create(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher added successfully.')
            return redirect('teacher_list')
    else:
        form = TeacherForm()
    return render(request, 'scheduler/teacher_form.html', {'form': form, 'title': 'Add Teacher'})


def teacher_edit(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher updated.')
            return redirect('teacher_list')
    else:
        form = TeacherForm(instance=teacher)
    return render(request, 'scheduler/teacher_form.html', {'form': form, 'title': 'Edit Teacher'})


def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        teacher.delete()
        messages.success(request, 'Teacher deleted.')
        return redirect('teacher_list')
    return render(request, 'scheduler/confirm_delete.html', {'obj': teacher, 'type': 'Teacher'})


# ─────────────────────────────────────────
# Divisions
# ─────────────────────────────────────────

def division_list(request):
    divisions = Division.objects.prefetch_related('divisionsubject_set__subject',
                                                   'divisionsubject_set__teacher').all()
    return render(request, 'scheduler/division_list.html', {'divisions': divisions})


def division_create(request):
    if request.method == 'POST':
        form = DivisionForm(request.POST)
        if form.is_valid():
            division = form.save()
            messages.success(request, 'Division added. Now assign subjects and teachers.')
            return redirect('division_subjects', pk=division.pk)
    else:
        form = DivisionForm()
    return render(request, 'scheduler/division_form.html', {'form': form, 'title': 'Add Division'})


def division_edit(request, pk):
    division = get_object_or_404(Division, pk=pk)
    if request.method == 'POST':
        form = DivisionForm(request.POST, instance=division)
        if form.is_valid():
            form.save()
            messages.success(request, 'Division updated.')
            return redirect('division_list')
    else:
        form = DivisionForm(instance=division)
    return render(request, 'scheduler/division_form.html', {'form': form, 'title': 'Edit Division'})


def division_delete(request, pk):
    division = get_object_or_404(Division, pk=pk)
    if request.method == 'POST':
        division.delete()
        messages.success(request, 'Division deleted.')
        return redirect('division_list')
    return render(request, 'scheduler/confirm_delete.html', {'obj': division, 'type': 'Division'})


def division_subjects(request, pk):
    """Manage subject-teacher assignments for a division."""
    division = get_object_or_404(Division, pk=pk)
    assignments = DivisionSubject.objects.filter(division=division).select_related('subject', 'teacher')

    if request.method == 'POST':
        form = DivisionSubjectForm(request.POST)
        if form.is_valid():
            ds = form.save(commit=False)
            ds.division = division
            try:
                ds.save()
                messages.success(request, 'Assignment added.')
            except Exception:
                messages.error(request, 'That subject is already assigned to this division.')
            return redirect('division_subjects', pk=pk)
    else:
        form = DivisionSubjectForm()

    return render(request, 'scheduler/division_subjects.html', {
        'division': division,
        'assignments': assignments,
        'form': form,
    })


def division_subject_delete(request, pk):
    ds = get_object_or_404(DivisionSubject, pk=pk)
    division_pk = ds.division.pk
    ds.delete()
    messages.success(request, 'Assignment removed.')
    return redirect('division_subjects', pk=division_pk)


# ─────────────────────────────────────────
# Timetable Generation
# ─────────────────────────────────────────

def generate_view(request):
    teachers = Teacher.objects.all()

    if request.method == 'POST':
        form = GenerateForm(request.POST)
        if form.is_valid():
            days = form.cleaned_data['selected_days']
            periods_per_day = form.cleaned_data['periods_per_day']
            free_hours_json = form.cleaned_data.get('free_hours_data', '{}')

            # Apply teacher free hours from the submitted JSON
            try:
                free_hours_map = json.loads(free_hours_json) if free_hours_json else {}
            except json.JSONDecodeError:
                free_hours_map = {}

            for teacher_id_str, fh_data in free_hours_map.items():
                try:
                    teacher = Teacher.objects.get(pk=int(teacher_id_str))
                    teacher.set_free_hours(fh_data)
                    teacher.save()
                except Teacher.DoesNotExist:
                    pass

            # Run generator
            try:
                run = generate_timetable(days=days, periods_per_day=periods_per_day)
                messages.success(request, f'Timetable generated successfully! ({run.entries.count()} entries created)')
                return redirect('timetable_result', pk=run.pk)
            except SchedulingError as e:
                messages.error(request, f'Scheduling failed: {e}')
    else:
        form = GenerateForm()

    return render(request, 'scheduler/generate.html', {
        'form': form,
        'teachers': teachers,
        'days_list': [
            ('MON', 'Monday'), ('TUE', 'Tuesday'), ('WED', 'Wednesday'),
            ('THU', 'Thursday'), ('FRI', 'Friday'), ('SAT', 'Saturday'),
        ],
    })


def timetable_result(request, pk):
    run = get_object_or_404(GenerationRun, pk=pk)
    entries = run.entries.select_related('division', 'subject', 'teacher').all()

    days = run.get_days_list()
    periods = list(range(1, run.periods_per_day + 1))

    # Group entries by division
    divisions = Division.objects.filter(
        timetableentry__run=run
    ).distinct().order_by('grade', 'name')

    DAY_LABELS = dict(DAYS_OF_WEEK)

    # Build grid per division: grid[division][day][period] = entry
    grids = {}
    for division in divisions:
        grid = {day: {p: None for p in periods} for day in days}
        for entry in entries.filter(division=division):
            if entry.day in grid and entry.period in grid[entry.day]:
                grid[entry.day][entry.period] = entry
        grids[division] = grid

    return render(request, 'scheduler/timetable_result.html', {
        'run': run,
        'days': days,
        'day_labels': DAY_LABELS,
        'periods': periods,
        'divisions': divisions,
        'grids': grids,
        'entry_count': entries.count(),
    })


def timetable_list(request):
    runs = GenerationRun.objects.all()
    return render(request, 'scheduler/timetable_list.html', {'runs': runs})


def timetable_delete(request, pk):
    run = get_object_or_404(GenerationRun, pk=pk)
    if request.method == 'POST':
        run.delete()
        messages.success(request, 'Timetable run deleted.')
        return redirect('timetable_list')
    return render(request, 'scheduler/confirm_delete.html', {'obj': run, 'type': 'Timetable Run'})
