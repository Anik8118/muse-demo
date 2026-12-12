"""Admin for the Library Management System."""
from django.contrib import admin

from .models import Author, Book, Category, Issue, Member


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'book_count')
    search_fields = ('name',)

    def book_count(self, obj):
        return obj.books.count()
    book_count.short_description = 'Books'


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'book_count')
    search_fields = ('name', 'email')

    def book_count(self, obj):
        return obj.books.count()
    book_count.short_description = 'Books'


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'category',
                    'total_copies', 'available_copies')
    list_filter = ('category', 'author')
    search_fields = ('title', 'author__name', 'isbn')


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'membership_id', 'email', 'phone',
                    'joined_date', 'is_active', 'active_loan_count')
    list_filter = ('is_active', 'joined_date')
    search_fields = ('name', 'email', 'membership_id')

    def active_loan_count(self, obj):
        return obj.active_loans.count()
    active_loan_count.short_description = 'Books out'


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = ('book', 'member', 'issue_date', 'due_date',
                    'return_date', 'status', 'is_overdue')
    list_filter = ('status', 'issue_date', 'due_date')
    search_fields = ('book__title', 'member__name', 'book__isbn')
    date_hierarchy = 'due_date'
