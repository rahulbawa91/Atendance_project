from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
import json
from datetime import datetime

from .models import Student, Department, AttendanceRecord


@require_http_methods(["GET"])
def api_students_list(request):
    """API endpoint to list all students"""
    try:
        department_id = request.GET.get('department')
        search_query = request.GET.get('search', '')
        page_number = request.GET.get('page', 1)
        
        students = Student.objects.filter(is_active=True).select_related('department')
        
        if department_id:
            students = students.filter(department_id=department_id)
        
        if search_query:
            students = students.filter(
                roll_number__icontains=search_query
            ) | students.filter(
                first_name__icontains=search_query
            ) | students.filter(
                last_name__icontains=search_query
            )
        
        # Pagination
        paginator = Paginator(students, 20)
        page_obj = paginator.get_page(page_number)
        
        data = {
            'count': paginator.count,
            'pages': paginator.num_pages,
            'current_page': page_obj.number,
            'results': [
                {
                    'id': student.id,
                    'roll_number': student.roll_number,
                    'first_name': student.first_name,
                    'last_name': student.last_name,
                    'full_name': student.full_name,
                    'email': student.email,
                    'phone': student.phone,
                    'department': {
                        'id': student.department.id,
                        'name': student.department.name,
                        'code': student.department.code
                    },
                    'gender': student.get_gender_display(),
                    'date_of_birth': student.date_of_birth.isoformat(),
                    'enrollment_date': student.enrollment_date.isoformat(),
                }
                for student in page_obj
            ]
        }
        
        return JsonResponse(data, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def api_student_detail(request, student_id):
    """API endpoint to get student details"""
    try:
        student = Student.objects.select_related('department').get(id=student_id, is_active=True)
        
        # Get recent attendance
        recent_attendance = AttendanceRecord.objects.filter(
            student=student
        ).order_by('-date')[:30]
        
        # Calculate statistics
        total_days = recent_attendance.count()
        present_days = recent_attendance.filter(status='P').count()
        attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
        
        data = {
            'id': student.id,
            'roll_number': student.roll_number,
            'full_name': student.full_name,
            'email': student.email,
            'phone': student.phone,
            'department': {
                'id': student.department.id,
                'name': student.department.name,
                'code': student.department.code
            },
            'gender': student.get_gender_display(),
            'date_of_birth': student.date_of_birth.isoformat(),
            'enrollment_date': student.enrollment_date.isoformat(),
            'statistics': {
                'total_days': total_days,
                'present_days': present_days,
                'absent_days': recent_attendance.filter(status='A').count(),
                'late_days': recent_attendance.filter(status='L').count(),
                'attendance_percentage': round(attendance_percentage, 2)
            },
            'recent_attendance': [
                {
                    'date': record.date.isoformat(),
                    'status': record.get_status_display(),
                    'remarks': record.remarks
                }
                for record in recent_attendance
            ]
        }
        
        return JsonResponse(data, status=200)
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Student not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def api_mark_attendance(request):
    """API endpoint to mark attendance"""
    try:
        data = json.loads(request.body)
        
        date_str = data.get('date')
        attendance_data = data.get('attendance', [])
        
        if not date_str or not attendance_data:
            return JsonResponse({'error': 'Date and attendance data required'}, status=400)
        
        attendance_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        created_records = []
        for item in attendance_data:
            student_id = item.get('student_id')
            status = item.get('status')
            remarks = item.get('remarks', '')
            
            if not student_id or not status:
                continue
            
            try:
                student = Student.objects.get(id=student_id, is_active=True)
                record, created = AttendanceRecord.objects.update_or_create(
                    student=student,
                    date=attendance_date,
                    defaults={
                        'status': status,
                        'remarks': remarks,
                        'marked_by': 'API'
                    }
                )
                created_records.append({
                    'student_id': student.id,
                    'roll_number': student.roll_number,
                    'status': record.get_status_display(),
                    'created': created
                })
            except Student.DoesNotExist:
                continue
        
        return JsonResponse({
            'success': True,
            'message': f'Marked attendance for {len(created_records)} students',
            'records': created_records
        }, status=201)
    
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def api_attendance_report(request):
    """API endpoint to get attendance report"""
    try:
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        department_id = request.GET.get('department')
        student_id = request.GET.get('student')
        
        if not start_date or not end_date:
            return JsonResponse({'error': 'Start date and end date required'}, status=400)
        
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        records = AttendanceRecord.objects.filter(
            date__range=[start, end]
        ).select_related('student', 'student__department')
        
        if department_id:
            records = records.filter(student__department_id=department_id)
        
        if student_id:
            records = records.filter(student_id=student_id)
        
        # Calculate statistics
        total = records.count()
        present = records.filter(status='P').count()
        absent = records.filter(status='A').count()
        late = records.filter(status='L').count()
        excused = records.filter(status='E').count()
        
        data = {
            'period': {
                'start_date': start_date,
                'end_date': end_date
            },
            'statistics': {
                'total_records': total,
                'present': present,
                'absent': absent,
                'late': late,
                'excused': excused,
                'attendance_percentage': round((present / total * 100), 2) if total > 0 else 0
            },
            'records': [
                {
                    'id': record.id,
                    'student': {
                        'id': record.student.id,
                        'roll_number': record.student.roll_number,
                        'name': record.student.full_name
                    },
                    'department': record.student.department.name,
                    'date': record.date.isoformat(),
                    'status': record.get_status_display(),
                    'remarks': record.remarks
                }
                for record in records[:100]  # Limit to 100 records
            ]
        }
        
        return JsonResponse(data, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def api_departments_list(request):
    """API endpoint to list all departments"""
    try:
        departments = Department.objects.all()
        
        data = {
            'count': departments.count(),
            'results': [
                {
                    'id': dept.id,
                    'name': dept.name,
                    'code': dept.code,
                    'student_count': dept.students.filter(is_active=True).count()
                }
                for dept in departments
            ]
        }
        
        return JsonResponse(data, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)