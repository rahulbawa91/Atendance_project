from django.urls import path
from . import api_views

urlpatterns = [
    path('students/', api_views.api_students_list, name='api_students_list'),
    path('students/<int:student_id>/', api_views.api_student_detail, name='api_student_detail'),
    path('departments/', api_views.api_departments_list, name='api_departments_list'),
    path('attendance/mark/', api_views.api_mark_attendance, name='api_mark_attendance'),
    path('attendance/report/', api_views.api_attendance_report, name='api_attendance_report'),
]