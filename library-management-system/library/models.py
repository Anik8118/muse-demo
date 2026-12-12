"""Models for the Library Management System."""
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    """A book category, e.g. Fiction, Science, History."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Author(models.Model):
    """A book author."""
    name = models.CharField(max_length=200)
    bio = models.TextField(blank=True)
    email = models.EmailField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('author_detail', args=[self.pk])


class Book(models.Model):
    """A book held by the library."""
    title = models.CharField(max_length=250)
    author = models.ForeignKey(
        Author, on_delete=models.CASCADE, related_name='books')
    isbn = models.CharField(
        'ISBN', max_length=20, unique=True,
        help_text='13-digit ISBN, e.g. 978-0-13-468599-1')
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='books')
    total_copies = models.PositiveIntegerField(default=1)
    published_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return f'{self.title} by {self.author.name}'

    def get_absolute_url(self):
        return reverse('book_detail', args=[self.pk])

    @property
    def copies_issued(self):
        """Copies currently out on loan."""
        return self.issues.filter(status='issued').count()

    @property
    def available_copies(self):
        """Copies on the shelf right now."""
        return max(self.total_copies - self.copies_issued, 0)

    @property
    def is_available(self):
        return self.available_copies > 0


class Member(models.Model):
    """A library member who can borrow books."""
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    membership_id = models.CharField(max_length=20, unique=True, blank=True)
    joined_date = models.DateField(default=timezone.localdate)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.membership_id})'

    def get_absolute_url(self):
        return reverse('member_detail', args=[self.pk])

    def save(self, *args, **kwargs):
        if not self.membership_id:
            last = Member.objects.order_by('-id').first()
            next_no = (last.id + 1) if last else 1
            self.membership_id = f'MEM-{next_no:04d}'
        super().save(*args, **kwargs)

    @property
    def active_loans(self):
        return self.issues.filter(status='issued')


class Issue(models.Model):
    """A book issued to a member, with due date and return tracking."""
    STATUS_CHOICES = [
        ('issued', 'Issued'),
        ('returned', 'Returned'),
    ]
    DEFAULT_LOAN_DAYS = 14

    book = models.ForeignKey(
        Book, on_delete=models.CASCADE, related_name='issues')
    member = models.ForeignKey(
        Member, on_delete=models.CASCADE, related_name='issues')
    issue_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(blank=True)
    return_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='issued')

    class Meta:
        ordering = ['-issue_date', 'due_date']

    def __str__(self):
        return f'{self.book.title} → {self.member.name} ({self.status})'

    def clean(self):
        """A book can only be issued when a copy is free, the member
        is active and the member does not already hold this book."""
        if self.status == 'issued' and self._state.adding:
            if not self.book.is_available:
                raise ValidationError(
                    f'No copies of "{self.book.title}" are available.')
            if not self.member.is_active:
                raise ValidationError(
                    f'Member {self.member.name} is not active.')
            if Issue.objects.filter(
                    book=self.book, member=self.member,
                    status='issued').exists():
                raise ValidationError(
                    f'{self.member.name} already has this book issued.')

    def save(self, *args, **kwargs):
        if not self.due_date:
            from datetime import datetime
            base = self.issue_date or timezone.localdate()
            if isinstance(base, datetime):
                base = base.date()
            self.due_date = base + timezone.timedelta(
                days=self.DEFAULT_LOAN_DAYS)
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        """True when still out and the due date has passed."""
        return self.status == 'issued' and self.due_date < timezone.now().date()

    @property
    def days_overdue(self):
        if not self.is_overdue:
            return 0
        return (timezone.now().date() - self.due_date).days

    def mark_returned(self):
        """Record the return of this book."""
        self.status = 'returned'
        self.return_date = timezone.now().date()
        self.save()
