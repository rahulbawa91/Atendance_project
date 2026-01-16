from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count
from django.http import HttpResponse
from datetime import date, datetime, timedelta
import csv

from .models import Student, Department, AttendanceRecord, AttendanceSummary
from .forms import StudentForm, AttendanceForm, BulkAttendanceForm, AttendanceReportForm, DepartmentForm


def dashboard(request):
    total_students = Student.objects.filter(is_active=True).count()
    total_departments = Department.objects.count()
    today = date.today()
    today_attendance = AttendanceRecord.objects.filter(date=today).count()
    today_present = AttendanceRecord.objects.filter(date=today, status='P').count()
    
    recent_attendance = AttendanceRecord.objects.select_related('student', 'student__department').order_by('-date', '-created_at')[:10]
    
    context = {
        'total_students': total_students,
        'total_departments': total_departments,
        'today_attendance': today_attendance,
        'today_present': today_present,
        'recent_attendance': recent_attendance,
    }
    return render(request, 'attendance/dashboard.html', context)


def student_list(request):
    query = request.GET.get('q', '')
    department_id = request.GET.get('department', '')
    
    students = Student.objects.select_related('department').filter(is_active=True)
    
    if query:
        students = students.filter(
            Q(roll_number__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )
    
    if department_id:
        students = students.filter(department_id=department_id)
    
    departments = Department.objects.all()
    
    context = {
        'students': students,
        'departments': departments,
        'query': query,
        'selected_department': department_id,
    }
    return render(request, 'attendance/student_list.html', context)


def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully!')
            return redirect('student_list')
    else:
        form = StudentForm()
    
    return render(request, 'attendance/student_form.html', {'form': form, 'title': 'Add Student'})


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully!')
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    
    return render(request, 'attendance/student_form.html', {'form': form, 'title': 'Update Student'})


def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.is_active = False
        student.save()
        messages.success(request, 'Student deactivated successfully!')
        return redirect('student_list')
    
    return render(request, 'attendance/student_confirm_delete.html', {'student': student})


def mark_attendance(request):
    form = BulkAttendanceForm(request.POST or None)

    students = Student.objects.filter(is_active=True).select_related('department')
    selected_date = date.today()

    # Filter by department (GET or POST)
    if form.is_valid():
        department = form.cleaned_data.get('department')
        if department:
            students = students.filter(department=department)
        selected_date = form.cleaned_data.get('date')

    # Save attendance (POST)
    if request.method == 'POST' and form.is_valid():
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            if status:
                AttendanceRecord.objects.update_or_create(
                    student=student,
                    date=selected_date,
                    defaults={
                        'status': status,
                        'marked_by': request.user.username if request.user.is_authenticated else 'Admin'
                    }
                )
        messages.success(request, f'Attendance marked successfully for {selected_date}')
        return redirect('mark_attendance')

    # Fetch existing attendance
    attendance_map = {
        r.student_id: r.status
        for r in AttendanceRecord.objects.filter(date=selected_date)
    }

    # Attach status directly to student
    for student in students:
        student.attendance_status = attendance_map.get(student.id, "")

    context = {
        'form': form,
        'students': students,
    }

    return render(request, 'attendance/mark_attendance.html', context)

def attendance_report(request):
    records = AttendanceRecord.objects.none()
    form = AttendanceReportForm()
    
    if request.method == 'GET' and request.GET.get('start_date'):
        form = AttendanceReportForm(request.GET)
        if form.is_valid():
            start = form.cleaned_data['start_date']
            end = form.cleaned_data['end_date']
            department = form.cleaned_data.get('department')
            student = form.cleaned_data.get('student')
            
            records = AttendanceRecord.objects.filter(
                date__range=[start, end]
            ).select_related('student', 'student__department')
            
            if department:
                records = records.filter(student__department=department)
            
            if student:
                records = records.filter(student=student)
            
            # Calculate statistics
            total_records = records.count()
            present_count = records.filter(status='P').count()
            absent_count = records.filter(status='A').count()
            late_count = records.filter(status='L').count()
            excused_count = records.filter(status='E').count()
            
            context = {
                'form': form,
                'records': records,
                'total_records': total_records,
                'present_count': present_count,
                'absent_count': absent_count,
                'late_count': late_count,
                'excused_count': excused_count,
            }
            return render(request, 'attendance/attendance_report.html', context)
    
    return render(request, 'attendance/attendance_report.html', {'form': form})


def export_attendance_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Roll Number', 'Student Name', 'Department', 'Date', 'Status', 'Remarks'])
    
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    records = AttendanceRecord.objects.select_related('student', 'student__department')
    
    if start_date and end_date:
        records = records.filter(date__range=[start_date, end_date])
    
    for record in records:
        writer.writerow([
            record.student.roll_number,
            record.student.full_name,
            record.student.department.name,
            record.date,
            record.get_status_display(),
            record.remarks
        ])
    
    return response