# Blog — Django App

A complete Django blog. Write posts with categories and tags, publish or
keep them as drafts, search and filter by category or tag, and leave
comments on posts. Full Django admin support included.

## Features

- **Posts:** create, edit, view and delete posts (title, auto-generated
  unique slug, content, author, category, tags, draft/published status,
  published date); search by title, content or author name
- **Categories:** create and list categories, filter posts by category
- **Tags:** create and list tags, filter posts by tag
- **Comments:** leave a comment on a post; comments can be approved or
  hidden from the admin
- **Home page:** latest published posts plus counts for posts, drafts,
  categories and comments
- Django admin with search, filters, inline comments per post and
  auto-filled slugs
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

Then open http://127.0.0.1:8000/ for the blog home page and
http://127.0.0.1:8000/admin/ for the Django admin.

## Project structure

```
blog/
├── manage.py
├── requirements.txt
├── blog_project/        # project settings and URLs
│   ├── settings.py
│   └── urls.py
└── blog/                # the blog app
    ├── models.py        # Category, Tag, Post, Comment
    ├── views.py         # home / post / category / tag views
    ├── forms.py         # ModelForms for posts, categories, tags, comments
    ├── urls.py
    ├── admin.py
    └── templates/blog/  # home, list, detail and form pages
```

## Tests / checks

```bash
python manage.py check
python -m py_compile manage.py blog_project/*.py blog/*.py
python manage.py test
```
