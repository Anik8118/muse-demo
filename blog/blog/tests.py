"""Smoke tests for the Blog app."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Category, Comment, Post, Tag

User = get_user_model()


class BlogSmokeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='anik', password='x')
        self.category = Category.objects.create(name='Tech')
        self.tag = Tag.objects.create(name='django')
        self.post = Post.objects.create(
            title='Hello Django', content='First post content.',
            author=self.user, category=self.category, status='published',
            published_at=timezone.now())
        self.post.tags.add(self.tag)
        self.draft = Post.objects.create(
            title='Draft Post', content='Not published yet.',
            author=self.user, status='draft')
        Comment.objects.create(
            post=self.post, author_name='Reader', body='Nice post!')

    def test_home(self):
        self.assertEqual(self.client.get(reverse('home')).status_code, 200)

    def test_post_list(self):
        response = self.client.get(reverse('post_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello Django')
        self.assertNotContains(response, 'Draft Post')

    def test_post_list_search(self):
        response = self.client.get(reverse('post_list'), {'q': 'Hello'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello Django')

    def test_post_list_by_category(self):
        response = self.client.get(
            reverse('post_list_by_category', args=['tech']))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello Django')

    def test_post_list_by_tag(self):
        response = self.client.get(reverse('post_list'), {'tag': 'django'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello Django')

    def test_post_detail_and_comment(self):
        url = reverse('post_detail', args=['hello-django'])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nice post!')
        response = self.client.post(url, {
            'author_name': 'Second Reader',
            'author_email': '',
            'body': 'Great read.',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Comment.objects.filter(body='Great read.').exists())

    def test_post_create(self):
        response = self.client.post(reverse('post_create'), {
            'title': 'New Post', 'content': 'Body here.',
            'author': self.user.pk, 'category': self.category.pk,
            'status': 'published',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title='New Post').exists())

    def test_post_update_and_delete(self):
        response = self.client.post(
            reverse('post_update', args=['hello-django']), {
                'title': 'Hello Django Updated', 'content': 'Updated.',
                'author': self.user.pk, 'category': self.category.pk,
                'status': 'published',
            })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Post.objects.filter(title='Hello Django Updated').exists())
        # The slug stays 'hello-django': slugs are stable once set.
        response = self.client.post(
            reverse('post_delete', args=['hello-django']))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Post.objects.filter(slug='hello-django')
                         .exists())

    def test_admin_login_page(self):
        self.assertEqual(
            self.client.get('/admin/login/').status_code, 200)
