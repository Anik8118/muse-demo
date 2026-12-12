"""Tests for the Library Management System."""
from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Author, Book, Category, Issue, Member


class LibraryModelTests(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name='Humayun Ahmed')
        self.category = Category.objects.create(name='Fiction')
        self.book = Book.objects.create(
            title='Himu', author=self.author, isbn='978-984-123456-7',
            category=self.category, total_copies=2)
        self.member = Member.objects.create(
            name='Anik Hasan', email='anik@example.com')
        self.member2 = Member.objects.create(
            name='Sara Khan', email='sara@example.com')

    def test_book_str_and_availability(self):
        self.assertEqual(str(self.book), 'Himu by Humayun Ahmed')
        self.assertEqual(self.book.available_copies, 2)
        self.assertTrue(self.book.is_available)

    def test_member_id_auto_generated(self):
        self.assertTrue(self.member.membership_id.startswith('MEM-'))
        self.assertEqual(self.member.membership_id, 'MEM-0001')

    def test_issue_reduces_available_copies(self):
        Issue.objects.create(book=self.book, member=self.member)
        self.book.refresh_from_db()
        self.assertEqual(self.book.copies_issued, 1)
        self.assertEqual(self.book.available_copies, 1)

    def test_issue_sets_default_due_date_14_days(self):
        issue = Issue.objects.create(book=self.book, member=self.member)
        self.assertEqual(issue.due_date, date.today() + timedelta(days=14))

    def test_cannot_issue_when_no_copies_available(self):
        Issue.objects.create(book=self.book, member=self.member)
        Issue.objects.create(book=self.book, member=self.member2)
        third = Member.objects.create(name='Rafi', email='rafi@example.com')
        issue = Issue(book=self.book, member=third)
        with self.assertRaises(ValidationError):
            issue.full_clean()

    def test_cannot_issue_same_book_twice_to_same_member(self):
        Issue.objects.create(book=self.book, member=self.member)
        issue = Issue(book=self.book, member=self.member)
        with self.assertRaises(ValidationError):
            issue.full_clean()

    def test_return_restores_availability(self):
        issue = Issue.objects.create(book=self.book, member=self.member)
        issue.mark_returned()
        self.assertEqual(issue.status, 'returned')
        self.assertEqual(issue.return_date, date.today())
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)

    def test_overdue_detection(self):
        issue = Issue.objects.create(
            book=self.book, member=self.member,
            due_date=date.today() - timedelta(days=3))
        self.assertTrue(issue.is_overdue)
        self.assertEqual(issue.days_overdue, 3)
        issue.mark_returned()
        self.assertFalse(issue.is_overdue)


class LibraryViewTests(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name='J.K. Rowling')
        self.other_author = Author.objects.create(name='George Orwell')
        self.book = Book.objects.create(
            title='Harry Potter', author=self.author,
            isbn='978-0-7475-3269-6', total_copies=3)
        self.book2 = Book.objects.create(
            title='1984', author=self.other_author,
            isbn='978-0-452-28423-4', total_copies=1)
        self.member = Member.objects.create(
            name='Anik Hasan', email='anik@example.com')

    def test_dashboard_returns_200_with_counts(self):
        Issue.objects.create(book=self.book, member=self.member)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Total Books')
        self.assertContains(response, 'Harry Potter')
        self.assertContains(response, 'Overdue')

    def test_search_by_title(self):
        response = self.client.get(reverse('book_list'), {'q': 'Harry'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Harry Potter')
        self.assertNotContains(response, '1984')

    def test_search_by_author(self):
        response = self.client.get(reverse('book_list'), {'q': 'Orwell'})
        self.assertContains(response, '1984')
        self.assertNotContains(response, 'Harry Potter')

    def test_search_by_isbn(self):
        response = self.client.get(
            reverse('book_list'), {'q': '978-0-452-28423-4'})
        self.assertContains(response, '1984')

    def test_book_detail_and_member_list_pages(self):
        self.assertEqual(
            self.client.get(reverse('book_detail', args=[self.book.pk]))
            .status_code, 200)
        self.assertEqual(
            self.client.get(reverse('member_list')).status_code, 200)
        self.assertEqual(
            self.client.get(reverse('issue_list')).status_code, 200)
        self.assertEqual(
            self.client.get(reverse('author_list')).status_code, 200)

    def test_issue_book_via_post(self):
        response = self.client.post(reverse('issue_book'), {
            'book': self.book.pk, 'member': self.member.pk,
            'issue_date': str(date.today()),
            'due_date': str(date.today() + timedelta(days=14)),
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Issue.objects.filter(status='issued').count(), 1)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)

    def test_issue_blocked_when_no_copies_via_post(self):
        Issue.objects.create(book=self.book2, member=self.member)
        other = Member.objects.create(name='Sara', email='sara@example.com')
        response = self.client.post(reverse('issue_book'), {
            'book': self.book2.pk, 'member': other.pk,
            'issue_date': str(date.today()),
            'due_date': str(date.today() + timedelta(days=14)),
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Issue.objects.filter(status='issued').count(), 1)

    def test_return_book_via_post(self):
        issue = Issue.objects.create(book=self.book, member=self.member)
        response = self.client.post(
            reverse('return_book', args=[issue.pk]))
        self.assertEqual(response.status_code, 302)
        issue.refresh_from_db()
        self.assertEqual(issue.status, 'returned')

    def test_dashboard_shows_overdue_count(self):
        Issue.objects.create(
            book=self.book, member=self.member,
            due_date=date.today() - timedelta(days=2))
        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, 'Overdue')
