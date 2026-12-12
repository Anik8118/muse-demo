# Library Management System — Django App

A complete Django library management system. Catalogue books with authors
and categories, register members, issue and return books with due dates,
search by title, author or ISBN, and watch the dashboard for counts,
overdue books and recent loans. Full Django admin support included.

## Features

- **Books:** title, author, unique ISBN, category, total copies, published
  date, description; available copies computed live from active loans
- **Authors:** name, bio, email, with per-author book list
- **Categories:** group books, filter the book list by category
- **Members:** name, email, phone, auto-generated membership ID
  (`MEM-0001`, …), joined date, active/inactive status
- **Issue / Return:** issue a book to an active member with a due date
  (defaults to a 14-day loan); return frees the copy and records the
  return date; a book cannot be issued when no copy is free, to an
  inactive member, or twice to the same member
- **Search:** books by title, author name or ISBN; members by name, email
  or membership ID
- **Dashboard:** total books, titles, issued, available, overdue, members
  and authors, plus an overdue list and recent issues
- **Overdue tracking:** loans past their due date are flagged on the
  dashboard, issue list, book and member pages
- Django admin with search, filters and per-model counts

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
library-management-system/
├── manage.py
├── requirements.txt
├── library_project/     # project settings and URLs
│   ├── settings.py
│   └── urls.py
└── library/             # the library app
    ├── models.py        # Category, Author, Book, Member, Issue
    ├── views.py         # dashboard / book / author / member / issue views
    ├── forms.py         # ModelForms for books, authors, members, issues
    ├── urls.py
    ├── admin.py
    └── templates/library/  # dashboard, list, detail and form pages
```

## Tests / checks

```bash
python manage.py check
python -m py_compile manage.py library_project/*.py library/*.py
python manage.py test
```
