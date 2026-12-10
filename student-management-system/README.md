# Student Management System — Django App

A complete Django student management system. Manage departments, courses,
students and course enrollments, with search and filtering, a dashboard with
counts, and full Django admin support.

## Features

- **Students:** add, edit, view and delete students (name, unique student ID,
  email, phone, gender, date of birth, department, enrollment date, address,
  active status); search by name, student ID or email; filter by department
- **Departments:** add and list departments with course and student counts
- **Courses:** add and list courses with code, title, department and credits
- **Enrollments:** enroll a student in a course for a semester, record grades
- **Dashboard:** totals for students, departments, courses and enrollments,
  plus the most recent students
- Django admin with search, filters and inline enrollments per student
- SQLite database (no extra setup)

## How to run

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. (Optional) Create an admin user
python manage.py createsuperuser

# 5. Start the development server
python manage.py runserver
```

Then open http://127.0.0.1:8000/ for the dashboard and
http://127.0.0.1:8000/admin/ for the Django admin.

## Project structure

```
student-management-system/
├── manage.py
├── requirements.txt
├── student_project/     # project settings and URLs
│   ├── settings.py
│   └── urls.py
└── students/            # the student management app
    ├── models.py        # Department, Course, Student, Enrollment
    ├── views.py         # dashboard / student / department / course / enrollment views
    ├── forms.py         # ModelForms for each model
    ├── urls.py
    ├── admin.py
    └── templates/students/  # dashboard, list, detail and form pages
```

## Tests / checks

```bash
python manage.py check
python -m py_compile manage.py student_project/*.py students/*.py
python manage.py test
```
