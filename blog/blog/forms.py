"""Forms for the Blog app."""
from django import forms

from .models import Category, Comment, Post, Tag


class PostForm(forms.ModelForm):
    """Create / edit a blog post."""

    class Meta:
        model = Post
        fields = ['title', 'content', 'author', 'category', 'tags', 'status',
                  'published_at']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 12}),
            'published_at': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}),
        }


class CategoryForm(forms.ModelForm):
    """Create / edit a category."""

    class Meta:
        model = Category
        fields = ['name', 'description']


class TagForm(forms.ModelForm):
    """Create / edit a tag."""

    class Meta:
        model = Tag
        fields = ['name']


class CommentForm(forms.ModelForm):
    """Leave a comment on a post."""

    class Meta:
        model = Comment
        fields = ['author_name', 'author_email', 'body']
        widgets = {
            'body': forms.Textarea(attrs={'rows': 4}),
        }
