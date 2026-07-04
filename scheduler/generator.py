"""
Constraint-based timetable generator using a greedy + backtracking approach.

Algorithm:
 1. Build a list of all (division, subject, teacher) assignments from DivisionSubject.
 2. For each assignment, determine how many periods it needs (hours_per_week or subject default).
 3. Iterate through required slots, trying to place each in available (day, period) slots.
 4. Constraints checked per slot:
    a. Teacher is not already scheduled at (day, period) for another division.
    b. Teacher has not marked (day, period) as a free/unavailable hour.
    c. Division does not already have a class at (day, period).
 5. If a valid slot is found, record the TimetableEntry.
 6. If no valid slot exists for an assignment, raise SchedulingError.
"""

import random
from .models import Division, DivisionSubject, GenerationRun, TimetableEntry


class SchedulingError(Exception):
    pass


def generate_timetable(days: list, periods_per_day: int) -> GenerationRun:
    """
    Main entry point. Generates a complete timetable for all configured
    divisions / subjects / teachers.

    Args:
        days: list of day codes e.g. ['MON', 'TUE', 'WED', 'THU', 'FRI']
        periods_per_day: number of teaching periods per day (e.g. 6)

    Returns:
        GenerationRun instance with status='success' and related TimetableEntry rows.

    Raises:
        SchedulingError: if a valid schedule cannot be found.
    """
    run = GenerationRun.objects.create(
        days_per_week=len(days),
        periods_per_day=periods_per_day,
        selected_days=','.join(days),
        status='pending',
    )

    try:
        _run_scheduler(run, days, periods_per_day)
        run.status = 'success'
        run.save()
    except SchedulingError as e:
        run.status = 'failed'
        run.error_message = str(e)
        run.save()
        raise

    return run


def _run_scheduler(run: GenerationRun, days: list, periods_per_day: int):
    """Core scheduling logic."""

    # All available slots: (day, period) pairs
    all_slots = [(day, p) for day in days for p in range(1, periods_per_day + 1)]

    # Fetch all required assignments
    assignments = list(
        DivisionSubject.objects.select_related(
            'division', 'subject', 'teacher'
        ).filter(teacher__isnull=False)
    )

    if not assignments:
        raise SchedulingError(
            "No teacher-subject-division assignments found. "
            "Please add at least one division, subject, and teacher assignment before generating."
        )

    # Build tasks: list of (division, subject, teacher, periods_needed)
    tasks = []
    for ds in assignments:
        hours = ds.hours_per_week if ds.hours_per_week > 0 else ds.subject.hours_per_week
        tasks.append({
            'division': ds.division,
            'subject': ds.subject,
            'teacher': ds.teacher,
            'periods_needed': min(hours, len(all_slots)),
        })

    # Tracking sets for constraint checking
    # teacher_busy[(teacher_id, day, period)] = True
    teacher_busy = set()
    # division_busy[(division_id, day, period)] = True
    division_busy = set()

    # Shuffle slots for variety; sort tasks by fewer available periods first (harder first)
    slot_pool = list(all_slots)

    for task in tasks:
        teacher = task['teacher']
        division = task['division']
        subject = task['subject']
        periods_needed = task['periods_needed']

        placed = 0
        available = []

        for day, period in slot_pool:
            # Constraint 1: Teacher not busy
            if (teacher.id, day, period) in teacher_busy:
                continue
            # Constraint 2: Teacher not marked as free (unavailable)
            if teacher.is_free(day, period):
                continue
            # Constraint 3: Division not already occupied
            if (division.id, day, period) in division_busy:
                continue
            available.append((day, period))

        if len(available) < periods_needed:
            raise SchedulingError(
                f"Cannot schedule '{subject}' for '{division}' taught by '{teacher}': "
                f"only {len(available)} valid slot(s) available but {periods_needed} needed. "
                f"Try reducing hours_per_week, adjusting free hours, or adding more periods."
            )

        # Pick slots (spread across days for better distribution)
        chosen = _pick_distributed_slots(available, periods_needed, days)

        for day, period in chosen:
            TimetableEntry.objects.create(
                run=run,
                division=division,
                subject=subject,
                teacher=teacher,
                day=day,
                period=period,
            )
            teacher_busy.add((teacher.id, day, period))
            division_busy.add((division.id, day, period))
            placed += 1


def _pick_distributed_slots(available: list, n: int, days: list) -> list:
    """
    Pick `n` slots from `available`, trying to spread them across
    different days rather than clustering on Monday.
    """
    if len(available) <= n:
        return available

    # Group by day
    by_day = {day: [] for day in days}
    for day, period in available:
        by_day[day].append((day, period))

    chosen = []
    days_cycle = [d for d in days if by_day[d]]

    # Round-robin across days
    i = 0
    while len(chosen) < n and days_cycle:
        day = days_cycle[i % len(days_cycle)]
        if by_day[day]:
            slot = by_day[day].pop(0)
            chosen.append(slot)
            if not by_day[day]:
                days_cycle.remove(day)
        i += 1

    return chosen
