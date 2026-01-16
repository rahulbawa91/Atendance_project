from django.contrib import admin
from .models import Department, Student, AttendanceRecord, AttendanceSummary


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']
    list_filter = ['created_at']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['roll_number', 'full_name', 'department', 'email', 'is_active', 'enrollment_date']
    search_fields = ['roll_number', 'first_name', 'last_name', 'email']
    list_filter = ['department', 'is_active', 'gender', 'enrollment_date']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('roll_number', 'first_name', 'last_name', 'email', 'phone')
        }),
        ('Academic Information', {
            'fields': ('department', 'enrollment_date', 'is_active')
        }),
        ('Personal Information', {
            'fields': ('gender', 'date_of_birth', 'address', 'photo')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'status', 'marked_by', 'created_at']
    search_fields = ['student__roll_number', 'student__first_name', 'student__last_name']
    list_filter = ['status', 'date', 'student__department']
    date_hierarchy = 'date'
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Attendance Information', {
            'fields': ('student', 'date', 'status', 'marked_by', 'remarks')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AttendanceSummary)
class AttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = ['student', 'month', 'total_days', 'present_days', 'absent_days', 'attendance_percentage']
    search_fields = ['student__roll_number', 'student__first_name', 'student__last_name']
    list_filter = ['month', 'student__department']
    date_hierarchy = 'month'
    readonly_fields = ['attendance_percentage']