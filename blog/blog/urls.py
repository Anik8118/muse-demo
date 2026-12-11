"""URL routes for the blog app."""
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('posts/', views.post_list, name='post_list'),
    path('posts/add/', views.post_create, name='post_create'),
    path('posts/<slug:slug>/', views.post_detail, name='post_detail'),
    path('posts/<slug:slug>/edit/', views.post_update, name='post_update'),
    path('posts/<slug:slug>/delete/', views.post_delete, name='post_delete'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.category_create, name='category_create'),
    path('category/<slug:category_slug>/', views.post_list,
         name='post_list_by_category'),
    path('tags/', views.tag_list, name='tag_list'),
    path('tags/add/', views.tag_create, name='tag_create'),
]
