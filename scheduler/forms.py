from django import forms
from .models import Subject, Teacher, Division, DivisionSubject, DAYS_OF_WEEK

PERIOD_CHOICES = [(i, f"Period {i}") for i in range(1, 13)]


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code', 'hours_per_week', 'color']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Mathematics'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. MATH'}),
            'hours_per_week': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 30}),
            'color': forms.TextInput(attrs={'class': 'form-control color-input', 'type': 'color'}),
        }


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ['name', 'subjects']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}),
            'subjects': forms.CheckboxSelectMultiple(attrs={'class': 'subject-checkboxes'}),
        }


class DivisionForm(forms.ModelForm):
    class Meta:
        model = Division
        fields = ['name', 'grade']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. A'}),
            'grade': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Grade 10'}),
        }


class DivisionSubjectForm(forms.ModelForm):
    class Meta:
        model = DivisionSubject
        fields = ['subject', 'teacher', 'hours_per_week']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-control'}),
            'teacher': forms.Select(attrs={'class': 'form-control'}),
            'hours_per_week': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 30,
                                                       'placeholder': '0 = use subject default'}),
        }


DAY_CHOICES = [
    ('MON', 'Monday'),
    ('TUE', 'Tuesday'),
    ('WED', 'Wednesday'),
    ('THU', 'Thursday'),
    ('FRI', 'Friday'),
    ('SAT', 'Saturday'),
]


class GenerateForm(forms.Form):
    selected_days = forms.MultipleChoiceField(
        choices=DAY_CHOICES,
        initial=['MON', 'TUE', 'WED', 'THU', 'FRI'],
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'day-checkboxes'}),
        label='Working Days',
    )
    periods_per_day = forms.IntegerField(
        min_value=1, max_value=12, initial=6,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'id': 'id_periods_per_day'}),
        label='Periods per Day',
    )
    # Free hours are captured via JavaScript and submitted as JSON in a hidden field
    free_hours_data = forms.CharField(
        required=False,
        widget=forms.HiddenInput(attrs={'id': 'id_free_hours_data'}),
        label='',
    )
