"""Views for the Blog app."""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoryForm, CommentForm, PostForm, TagForm
from .models import Category, Comment, Post, Tag


def home(request):
    """Home page: latest published posts plus counts."""
    context = {
        'latest_posts': Post.objects.filter(
            status='published').select_related('author', 'category')[:5],
        'published_count': Post.objects.filter(status='published').count(),
        'draft_count': Post.objects.filter(status='draft').count(),
        'category_count': Category.objects.count(),
        'comment_count': Comment.objects.count(),
        'categories': Category.objects.all(),
    }
    return render(request, 'blog/home.html', context)


def post_list(request, category_slug=None):
    """List published posts, with search, category and tag filters."""
    posts = Post.objects.filter(status='published').select_related(
        'author', 'category').prefetch_related('tags')
    category = None
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        posts = posts.filter(category=category)
    tag_slug = request.GET.get('tag', '').strip()
    tag = None
    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        posts = posts.filter(tags=tag)
    query = request.GET.get('q', '').strip()
    if query:
        posts = posts.filter(
            Q(title__icontains=query)
            | Q(content__icontains=query)
            | Q(author__username__icontains=query)
        )
    context = {
        'posts': posts,
        'categories': Category.objects.all(),
        'tags': Tag.objects.all(),
        'category': category,
        'tag': tag,
        'query': query,
    }
    return render(request, 'blog/post_list.html', context)


def post_detail(request, slug):
    """Show one post with its approved comments and a comment form."""
    post = get_object_or_404(
        Post.objects.select_related('author', 'category')
                    .prefetch_related('tags'),
        slug=slug)
    comments = post.comments.filter(is_approved=True)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.save()
            messages.success(request, 'Your comment was added.')
            return redirect(post)
    else:
        form = CommentForm()
    return render(request, 'blog/post_detail.html', {
        'post': post,
        'comments': comments,
        'form': form,
    })


def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save()
            messages.success(request, f'Post "{post.title}" created.')
            return redirect(post)
    else:
        form = PostForm()
    return render(request, 'blog/post_form.html',
                  {'form': form, 'title': 'Write a Post'})


def post_update(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            post = form.save()
            messages.success(request, f'Post "{post.title}" updated.')
            return redirect(post)
    else:
        form = PostForm(instance=post)
    return render(request, 'blog/post_form.html',
                  {'form': form, 'title': f'Edit: {post.title}'})


def post_delete(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if request.method == 'POST':
        title = post.title
        post.delete()
        messages.success(request, f'Post "{title}" deleted.')
        return redirect('post_list')
    return render(request, 'blog/post_confirm_delete.html', {'post': post})


def category_list(request):
    """List categories with their published-post counts."""
    categories = Category.objects.all()
    return render(request, 'blog/category_list.html',
                  {'categories': categories})


def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'Category "{category.name}" created.')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'blog/category_form.html',
                  {'form': form, 'title': 'Add a Category'})


def tag_list(request):
    tags = Tag.objects.all()
    return render(request, 'blog/tag_list.html', {'tags': tags})


def tag_create(request):
    if request.method == 'POST':
        form = TagForm(request.POST)
        if form.is_valid():
            tag = form.save()
            messages.success(request, f'Tag "{tag.name}" created.')
            return redirect('tag_list')
    else:
        form = TagForm()
    return render(request, 'blog/tag_form.html',
                  {'form': form, 'title': 'Add a Tag'})
