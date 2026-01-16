from django.core.management.base import BaseCommand
from django.utils import timezone
from attendance.models import Department, Student, AttendanceRecord
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = 'Populate database with sample data for testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--students',
            type=int,
            default=20,
            help='Number of students to create'
        )
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Number of days of attendance to generate'
        )

    def handle(self, *args, **options):
        num_students = options['students']
        num_days = options['days']

        self.stdout.write(self.style.SUCCESS('Starting data population...'))

        # Create Departments
        departments = [
            {'name': 'Computer Science', 'code': 'CS'},
            {'name': 'Electrical Engineering', 'code': 'EE'},
            {'name': 'Mechanical Engineering', 'code': 'ME'},
            {'name': 'Civil Engineering', 'code': 'CE'},
            {'name': 'Business Administration', 'code': 'BA'},
        ]

        dept_objects = []
        for dept_data in departments:
            dept, created = Department.objects.get_or_create(**dept_data)
            dept_objects.append(dept)
            if created:
                self.stdout.write(f'Created department: {dept.name}')

        # Create Students
        first_names = ['John', 'Jane', 'Michael', 'Emily', 'David', 'Sarah', 
                      'Chris', 'Lisa', 'James', 'Mary', 'Robert', 'Patricia',
                      'Daniel', 'Jennifer', 'Matthew', 'Linda', 'Andrew', 'Jessica']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia',
                     'Miller', 'Davis', 'Rodriguez', 'Martinez', 'Hernandez',
                     'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas']
        
        genders = ['M', 'F']
        
        students_created = 0
        for i in range(num_students):
            dept = random.choice(dept_objects)
            roll_num = f"{dept.code}{2024}{str(i+1).zfill(3)}"
            
            first = random.choice(first_names)
            last = random.choice(last_names)
            
            try:
                student, created = Student.objects.get_or_create(
                    roll_number=roll_num,
                    defaults={
                        'first_name': first,
                        'last_name': last,
                        'email': f"{first.lower()}.{last.lower()}{i}@university.edu",
                        'phone': f"+1{random.randint(2000000000, 9999999999)}",
                        'department': dept,
                        'gender': random.choice(genders),
                        'date_of_birth': date(2000 + random.randint(0, 5), 
                                             random.randint(1, 12), 
                                             random.randint(1, 28)),
                        'enrollment_date': date(2024, 1, 15),
                        'is_active': True
                    }
                )
                if created:
                    students_created += 1
                    self.stdout.write(f'Created student: {roll_num}')
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error creating student: {e}'))

        self.stdout.write(self.style.SUCCESS(f'Created {students_created} students'))

        # Create Attendance Records
        students = Student.objects.filter(is_active=True)
        start_date = date.today() - timedelta(days=num_days)
        
        records_created = 0
        for single_date in (start_date + timedelta(n) for n in range(num_days)):
            # Skip weekends
            if single_date.weekday() >= 5:
                continue
                
            for student in students:
                # 85% chance of being present
                status_choices = ['P'] * 85 + ['A'] * 10 + ['L'] * 3 + ['E'] * 2
                status = random.choice(status_choices)
                
                record, created = AttendanceRecord.objects.get_or_create(
                    student=student,
                    date=single_date,
                    defaults={
                        'status': status,
                        'marked_by': 'System'
                    }
                )
                
                if created:
                    records_created += 1

        self.stdout.write(self.style.SUCCESS(
            f'Created {records_created} attendance records for {num_days} days'
        ))
        
        self.stdout.write(self.style.SUCCESS('Data population completed successfully!'))