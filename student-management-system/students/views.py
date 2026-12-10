"""Views for the Student Management System."""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CourseForm, DepartmentForm, EnrollmentForm, StudentForm
from .models import Course, Department, Enrollment, Student


def dashboard(request):
    """Home page with counts and the most recent students."""
    context = {
        'student_count': Student.objects.count(),
        'active_student_count': Student.objects.filter(is_active=True).count(),
        'department_count': Department.objects.count(),
        'course_count': Course.objects.count(),
        'enrollment_count': Enrollment.objects.count(),
        'recent_students': Student.objects.all()[:8],
    }
    return render(request, 'students/dashboard.html', context)


def student_list(request):
    """List students, with search and department filter."""
    students = Student.objects.select_related('department').all()
    query = request.GET.get('q', '').strip()
    department_id = request.GET.get('department', '')
    if query:
        students = students.filter(
            Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(student_id__icontains=query)
            | Q(email__icontains=query)
        )
    if department_id:
        students = students.filter(department_id=department_id)
    context = {
        'students': students,
        'departments': Department.objects.all(),
        'query': query,
        'selected_department': department_id,
    }
    return render(request, 'students/student_list.html', context)


def student_detail(request, pk):
    student = get_object_or_404(
        Student.objects.select_related('department'), pk=pk)
    enrollments = student.enrollments.select_related('course').all()
    return render(request, 'students/student_detail.html', {
        'student': student,
        'enrollments': enrollments,
    })


def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f"Student {student} added.")
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm()
    return render(request, 'students/student_form.html',
                  {'form': form, 'title': 'Add Student'})


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f"Student {student} updated.")
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm(instance=student)
    return render(request, 'students/student_form.html',
                  {'form': form, 'title': 'Edit Student'})


def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        messages.success(request, f"Student {student} deleted.")
        student.delete()
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html',
                  {'student': student})


def department_list(request):
    departments = Department.objects.all()
    return render(request, 'students/department_list.html',
                  {'departments': departments})


def department_create(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Department added.")
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'students/department_form.html',
                  {'form': form, 'title': 'Add Department'})


def course_list(request):
    courses = Course.objects.select_related('department').all()
    return render(request, 'students/course_list.html',
                  {'courses': courses})


def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Course added.")
            return redirect('course_list')
    else:
        form = CourseForm()
    return render(request, 'students/course_form.html',
                  {'form': form, 'title': 'Add Course'})


def enrollment_create(request, student_pk=None):
    student = None
    if student_pk:
        student = get_object_or_404(Student, pk=student_pk)
    if request.method == 'POST':
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            enrollment = form.save()
            messages.success(
                request, f"{enrollment.student} enrolled in {enrollment.course}.")
            return redirect('student_detail', pk=enrollment.student.pk)
    else:
        form = EnrollmentForm(
            initial={'student': student} if student else None)
    return render(request, 'students/enrollment_form.html',
                  {'form': form, 'title': 'Enroll Student in Course'})
