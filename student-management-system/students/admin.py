"""Admin configuration for the Student Management System."""
from django.contrib import admin

from .models import Course, Department, Enrollment, Student


class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 1
    autocomplete_fields = ['course']


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'department', 'credit_hours')
    list_filter = ('department',)
    search_fields = ('code', 'title')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'first_name', 'last_name', 'email',
                    'department', 'enrollment_date', 'is_active')
    list_filter = ('department', 'is_active', 'gender')
    search_fields = ('first_name', 'last_name', 'student_id', 'email')
    inlines = [EnrollmentInline]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'semester', 'grade', 'enrolled_on')
    list_filter = ('semester', 'course')
    search_fields = ('student__first_name', 'student__last_name',
                     'course__code')
