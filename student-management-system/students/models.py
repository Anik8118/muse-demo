"""Models for the Student Management System."""
from django.db import models


class Department(models.Model):
    """An academic department, e.g. CSE, EEE, BBA."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True,
                            help_text="Short code, e.g. CSE")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class Course(models.Model):
    """A course offered by a department."""
    title = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True,
                            help_text="Course code, e.g. CSE101")
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name='courses')
    credit_hours = models.PositiveSmallIntegerField(default=3)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} — {self.title}"


class Student(models.Model):
    """A student enrolled at the institution."""
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    student_id = models.CharField(
        max_length=20, unique=True,
        help_text="Unique student ID, e.g. 21225103255")
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='M')
    date_of_birth = models.DateField(null=True, blank=True)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True,
        related_name='students')
    enrollment_date = models.DateField()
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Enrollment(models.Model):
    """A student enrolled in a course for a semester."""
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='enrollments')
    semester = models.CharField(max_length=30,
                                help_text="e.g. Fall 2026")
    grade = models.CharField(max_length=2, blank=True,
                             help_text="e.g. A+, A, B")
    enrolled_on = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course', 'semester')
        ordering = ['-enrolled_on']

    def __str__(self):
        return f"{self.student} → {self.course} ({self.semester})"
