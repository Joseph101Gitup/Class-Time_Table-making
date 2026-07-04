from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Subjects
    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/add/', views.subject_create, name='subject_create'),
    path('subjects/<int:pk>/edit/', views.subject_edit, name='subject_edit'),
    path('subjects/<int:pk>/delete/', views.subject_delete, name='subject_delete'),

    # Teachers
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('teachers/add/', views.teacher_create, name='teacher_create'),
    path('teachers/<int:pk>/edit/', views.teacher_edit, name='teacher_edit'),
    path('teachers/<int:pk>/delete/', views.teacher_delete, name='teacher_delete'),

    # Divisions
    path('divisions/', views.division_list, name='division_list'),
    path('divisions/add/', views.division_create, name='division_create'),
    path('divisions/<int:pk>/edit/', views.division_edit, name='division_edit'),
    path('divisions/<int:pk>/delete/', views.division_delete, name='division_delete'),
    path('divisions/<int:pk>/subjects/', views.division_subjects, name='division_subjects'),
    path('division-subject/<int:pk>/delete/', views.division_subject_delete, name='division_subject_delete'),

    # Timetable generation
    path('generate/', views.generate_view, name='generate'),
    path('timetables/', views.timetable_list, name='timetable_list'),
    path('timetables/<int:pk>/', views.timetable_result, name='timetable_result'),
    path('timetables/<int:pk>/delete/', views.timetable_delete, name='timetable_delete'),
]
