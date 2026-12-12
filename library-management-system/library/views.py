"""Views for the Library Management System."""
from django.contrib import messages
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import AuthorForm, BookForm, CategoryForm, IssueForm, MemberForm
from .models import Author, Book, Category, Issue, Member


def dashboard(request):
    """Home page: library counts and recent activity."""
    today = timezone.now().date()
    total_books = Book.objects.aggregate(
        total=Sum('total_copies'))['total'] or 0
    issued = Issue.objects.filter(status='issued').count()
    overdue = Issue.objects.filter(
        status='issued', due_date__lt=today).count()
    context = {
        'total_books': total_books,
        'total_titles': Book.objects.count(),
        'issued': issued,
        'available': total_books - issued,
        'overdue': overdue,
        'total_members': Member.objects.filter(is_active=True).count(),
        'total_authors': Author.objects.count(),
        'recent_issues': Issue.objects.select_related(
            'book', 'member')[:8],
        'overdue_issues': Issue.objects.filter(
            status='issued', due_date__lt=today).select_related(
            'book', 'member')[:8],
    }
    return render(request, 'library/dashboard.html', context)


def book_list(request):
    """List books, searchable by title, author or ISBN."""
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    books = Book.objects.select_related('author', 'category')
    if query:
        books = books.filter(
            Q(title__icontains=query)
            | Q(author__name__icontains=query)
            | Q(isbn__icontains=query))
    if category_id:
        books = books.filter(category_id=category_id)
    context = {
        'books': books,
        'query': query,
        'categories': Category.objects.all(),
        'selected_category': category_id,
    }
    return render(request, 'library/book_list.html', context)


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    context = {
        'book': book,
        'active_issues': book.issues.filter(
            status='issued').select_related('member'),
        'past_issues': book.issues.filter(
            status='returned').select_related('member')[:10],
    }
    return render(request, 'library/book_detail.html', context)


def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        book = form.save()
        messages.success(request, f'Book "{book.title}" added.')
        return redirect(book)
    return render(request, 'library/book_form.html',
                  {'form': form, 'title': 'Add Book'})


def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = BookForm(request.POST or None, instance=book)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Book "{book.title}" updated.')
        return redirect(book)
    return render(request, 'library/book_form.html',
                  {'form': form, 'title': f'Edit {book.title}'})


def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'Book "{title}" deleted.')
        return redirect('book_list')
    return render(request, 'library/book_confirm_delete.html',
                  {'book': book})


def author_list(request):
    return render(request, 'library/author_list.html',
                  {'authors': Author.objects.all()})


def author_detail(request, pk):
    author = get_object_or_404(Author, pk=pk)
    return render(request, 'library/author_detail.html',
                  {'author': author, 'books': author.books.all()})


def author_create(request):
    form = AuthorForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        author = form.save()
        messages.success(request, f'Author "{author.name}" added.')
        return redirect('author_list')
    return render(request, 'library/author_form.html',
                  {'form': form, 'title': 'Add Author'})


def category_list(request):
    return render(request, 'library/category_list.html',
                  {'categories': Category.objects.all()})


def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        category = form.save()
        messages.success(request, f'Category "{category.name}" added.')
        return redirect('category_list')
    return render(request, 'library/category_form.html',
                  {'form': form, 'title': 'Add Category'})


def member_list(request):
    query = request.GET.get('q', '').strip()
    members = Member.objects.all()
    if query:
        members = members.filter(
            Q(name__icontains=query)
            | Q(email__icontains=query)
            | Q(membership_id__icontains=query))
    return render(request, 'library/member_list.html',
                  {'members': members, 'query': query})


def member_detail(request, pk):
    member = get_object_or_404(Member, pk=pk)
    context = {
        'member': member,
        'active_loans': member.active_loans.select_related('book'),
        'past_loans': member.issues.filter(
            status='returned').select_related('book')[:10],
    }
    return render(request, 'library/member_detail.html', context)


def member_create(request):
    form = MemberForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        member = form.save()
        messages.success(
            request,
            f'Member "{member.name}" added ({member.membership_id}).')
        return redirect(member)
    return render(request, 'library/member_form.html',
                  {'form': form, 'title': 'Add Member'})


def issue_list(request):
    """All loans, filterable by status; overdue shown first."""
    status = request.GET.get('status', '')
    issues = Issue.objects.select_related('book', 'member')
    if status == 'overdue':
        issues = issues.filter(
            status='issued', due_date__lt=timezone.now().date())
    elif status in ('issued', 'returned'):
        issues = issues.filter(status=status)
    return render(request, 'library/issue_list.html',
                  {'issues': issues, 'status': status})


def issue_book(request):
    """Issue a book to a member."""
    form = IssueForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        issue = form.save()
        messages.success(
            request,
            f'"{issue.book.title}" issued to {issue.member.name}, '
            f'due {issue.due_date}.')
        return redirect('issue_list')
    return render(request, 'library/issue_form.html',
                  {'form': form, 'title': 'Issue a Book'})


def return_book(request, pk):
    """Mark a loan as returned, freeing the copy."""
    issue = get_object_or_404(Issue, pk=pk, status='issued')
    if request.method == 'POST':
        issue.mark_returned()
        messages.success(
            request,
            f'"{issue.book.title}" returned by {issue.member.name}.')
        return redirect('issue_list')
    return render(request, 'library/return_confirm.html',
                  {'issue': issue})
