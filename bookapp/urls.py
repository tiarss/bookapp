"""
URL configuration for bookapp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from books import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path("books/", views.book_list, name="book-list"),
    path("books/trash/", views.book_trash, name="book-trash"),
    path("books/add/", views.book_create, name="book-add"),
    path("books/<id>/edit/", views.book_edit, name="book-edit"),
    path("books/<id>/delete/", views.book_delete, name="book-delete"),

    path("authors/", views.author_list, name="author-list"),
    path("authors/add/", views.author_create, name="author-add"),
    path("authors/<id>/delete/", views.author_delete, name="author-delete"),
]
