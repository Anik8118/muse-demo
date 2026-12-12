"""Forms for the Library Management System."""
from django import forms

from .models import Author, Book, Category, Issue, Member


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']


class AuthorForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = ['name', 'bio', 'email']


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'isbn', 'category', 'total_copies',
                  'published_date', 'description']
        widgets = {
            'published_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ['name', 'email', 'phone', 'membership_id',
                  'joined_date', 'is_active']
        widgets = {
            'joined_date': forms.DateInput(attrs={'type': 'date'}),
        }
        help_texts = {
            'membership_id': 'Leave blank to auto-generate (MEM-0001, ...).',
        }


class IssueForm(forms.ModelForm):
    """Issue a book to a member. Due date defaults to 14 days out."""
    class Meta:
        model = Issue
        fields = ['book', 'member', 'issue_date', 'due_date']
        widgets = {
            'issue_date': forms.DateInput(attrs={'type': 'date'}),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }
        help_texts = {
            'due_date': 'Leave blank for the default 14-day loan.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['book'].queryset = Book.objects.all()
        self.fields['member'].queryset = Member.objects.filter(is_active=True)
