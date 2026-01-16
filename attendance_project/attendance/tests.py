from django.test import TestCase, Client
from django.urls import reverse
from datetime import date, timedelta
from .models import Department, Student, AttendanceRecord


class DepartmentModelTest(TestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name="Computer Science",
            code="CS"
        )
    
    def test_department_creation(self):
        self.assertEqual(self.department.name, "Computer Science")
        self.assertEqual(self.department.code, "CS")
        self.assertEqual(str(self.department), "Computer Science")


class StudentModelTest(TestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name="Computer Science",
            code="CS"
        )
        self.student = Student.objects.create(
            roll_number="CS2024001",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            phone="+1234567890",
            department=self.department,
            gender="M",
            date_of_birth=date(2000, 1, 1),
            enrollment_date=date(2024, 1, 1)
        )
    
    def test_student_creation(self):
        self.assertEqual(self.student.roll_number, "CS2024001")
        self.assertEqual(self.student.full_name, "John Doe")
        self.assertTrue(self.student.is_active)
    
    def test_student_string_representation(self):
        expected = "CS2024001 - John Doe"
        self.assertEqual(str(self.student), expected)


class AttendanceRecordModelTest(TestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name="Computer Science",
            code="CS"
        )
        self.student = Student.objects.create(
            roll_number="CS2024001",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            phone="+1234567890",
            department=self.department,
            gender="M",
            date_of_birth=date(2000, 1, 1),
            enrollment_date=date(2024, 1, 1)
        )
        self.attendance = AttendanceRecord.objects.create(
            student=self.student,
            date=date.today(),
            status="P",
            marked_by="Admin"
        )
    
    def test_attendance_creation(self):
        self.assertEqual(self.attendance.status, "P")
        self.assertEqual(self.attendance.student, self.student)
    
    def test_unique_together_constraint(self):
        with self.assertRaises(Exception):
            AttendanceRecord.objects.create(
                student=self.student,
                date=date.today(),
                status="A"
            )


class ViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.department = Department.objects.create(
            name="Computer Science",
            code="CS"
        )
        self.student = Student.objects.create(
            roll_number="CS2024001",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            phone="+1234567890",
            department=self.department,
            gender="M",
            date_of_birth=date(2000, 1, 1),
            enrollment_date=date(2024, 1, 1)
        )
    
    def test_dashboard_view(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'attendance/dashboard.html')
    
    def test_student_list_view(self):
        response = self.client.get(reverse('student_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "CS2024001")
    
    def test_student_create_view_get(self):
        response = self.client.get(reverse('student_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'attendance/student_form.html')
    
    def test_student_create_view_post(self):
        data = {
            'roll_number': 'CS2024002',
            'first_name': 'Jane',
            'last_name': 'Smith',
            'email': 'jane.smith@example.com',
            'phone': '+1234567891',
            'department': self.department.id,
            'gender': 'F',
            'date_of_birth': '2000-02-02',
            'enrollment_date': '2024-01-01',
            'is_active': True
        }
        response = self.client.post(reverse('student_create'), data)
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertEqual(Student.objects.count(), 2)
    
    def test_mark_attendance_view(self):
        response = self.client.get(reverse('mark_attendance'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'attendance/mark_attendance.html')
    
    def test_attendance_report_view(self):
        response = self.client.get(reverse('attendance_report'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'attendance/attendance_report.html')


class FormTestCase(TestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name="Computer Science",
            code="CS"
        )
    
    def test_student_form_valid(self):
        from .forms import StudentForm
        form_data = {
            'roll_number': 'CS2024001',
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john.doe@example.com',
            'phone': '+1234567890',
            'department': self.department.id,
            'gender': 'M',
            'date_of_birth': '2000-01-01',
            'enrollment_date': '2024-01-01',
            'is_active': True
        }
        form = StudentForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_student_form_invalid_email(self):
        from .forms import StudentForm
        form_data = {
            'roll_number': 'CS2024001',
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'invalid-email',
            'phone': '+1234567890',
            'department': self.department.id,
            'gender': 'M',
            'date_of_birth': '2000-01-01',
            'enrollment_date': '2024-01-01',
            'is_active': True
        }
        form = StudentForm(data=form_data)
        self.assertFalse(form.is_valid())