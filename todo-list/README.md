# Todo List — Django App

A simple, complete Django todo-list application. Create tasks, set a priority
and due date, mark them done, edit or delete them, and filter by status
(all / active / completed). Tasks are also manageable from the Django admin.

## Features

- Task model with title, description, priority (low / medium / high), due date and completion status
- List, create, edit, delete and toggle-complete views
- Filter tasks by all / active / completed
- Django admin with search, filters and inline completion toggle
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

Then open http://127.0.0.1:8000/ for the todo list and
http://127.0.0.1:8000/admin/ for the Django admin.

## Project structure

```
todo-list/
├── manage.py
├── requirements.txt
├── todo_project/        # project settings and URLs
│   ├── settings.py
│   └── urls.py
└── tasks/               # the todo app
    ├── models.py        # Task model
    ├── views.py         # list / create / edit / delete / toggle
    ├── forms.py         # TaskForm
    ├── urls.py
    ├── admin.py
    └── templates/tasks/ # list, form and delete-confirmation pages
```

## Tests / checks

```bash
python manage.py check
python -m py_compile manage.py todo_project/*.py tasks/*.py
```
