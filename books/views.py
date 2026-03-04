from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import QuerySet
from books.models import Book, Author, Brand, Category
from django.views.decorators.http import require_POST
from django.urls import reverse

def book_list(request: HttpRequest) -> HttpResponse:
    books: QuerySet[Book] = (
        Book.objects.select_related("author", "brand").prefetch_related("categories")
    )
    return render(request, "books/book_list.html", {"books": books})


def book_trash(request: HttpRequest) -> HttpResponse:
    deleted_books: QuerySet[Book] = (
        Book.all_objects.filter(is_deleted=True)
        .select_related("author", "brand")
        .prefetch_related("categories")
    )
    return render(request, "books/book_trash.html", {"books": deleted_books})


def book_create(request):
    authors = Author.objects.all()
    brands = Brand.objects.all()
    categories = Category.objects.all()

    if request.method == "POST":
        title = request.POST.get("title")
        isbn = request.POST.get("isbn")
        summary = request.POST.get("summary")
        author_id = request.POST.get("author")
        brand_id = request.POST.get("brand")
        category_ids = request.POST.getlist("categories")
        published_date = request.POST.get("published_date")

        # VALIDASI SEDERHANA
        if not title:
            return render(request, "books/book_form.html", {
                "error": "Title is required",
                "authors": authors,
                "brands": brands,
                "categories": categories
            })

        book = Book.objects.create(
            title=title,
            isbn=isbn,
            summary=summary,
            author_id=author_id if author_id else None,
            brand_id=brand_id if brand_id else None,
            published_date=published_date
        )

        book.categories.set(category_ids)

        return redirect("book-list")

    return render(request, "books/book_form.html", {
        "authors": authors,
        "brands": brands,
        "categories": categories
    })

def book_edit(request, id):
    book = get_object_or_404(Book, id=id)

    authors = Author.objects.all()
    brands = Brand.objects.all()
    categories = Category.objects.all()

    if request.method == "POST":
        book.title = request.POST.get("title")
        book.isbn = request.POST.get("isbn")
        book.summary = request.POST.get("summary")
        book.author_id = request.POST.get("author") or None
        book.brand_id = request.POST.get("brand") or None
        book.published_date = request.POST.get("published_date")
        book.save()

        book.categories.set(request.POST.getlist("categories"))

        return redirect("book-list")

    return render(request, "books/book_form.html", {
        "book": book,
        "authors": authors,
        "brands": brands,
        "categories": categories
    })

def book_delete(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == "POST":
        book.delete()
        return redirect("book-list")

    return render(request, "books/book_confirm_delete.html", {"book": book})

def author_list(request):
    authors = Author.objects.all()
    return render(request, "author/author_list.html", {"authors": authors})

def author_create(request):
    if request.method == "POST":
        name = request.POST.get("name")
        biography = request.POST.get("biography")
        birth_date = request.POST.get("birth_date")

        Author.objects.create(
            name=name,
            biography=biography,
            birth_date=birth_date
        )
        return redirect("author-list")

    return render(request, "author/author_form.html")

def author_edit(request, id):
    author = get_object_or_404(Author, id=id)

    if request.method == "POST":
        author.name = request.POST.get("name")
        author.biography = request.POST.get("biography")
        author.birth_date = request.POST.get("birth_date")
        author.save()
        return redirect("author-list")

    return render(request, "author/author_form.html", {"author": author})

@require_POST
def author_delete(id):
    author = get_object_or_404(Author, id=id)
    author.delete()
    return reverse("author-list")

# class BookListView(ListView):
#     model = Book
#     template_name = "books/book_list.html"
#     context_object_name = "books"

# class BookCreateView(CreateView):
#     model = Book
#     form_class = BookForm
#     template_name = "books/book_form.html"
#     success_url = reverse_lazy("book-list")

# class BookUpdateView(UpdateView):
#     model = Book
#     form_class = BookForm
#     template_name = "books/book_form.html"
#     success_url = reverse_lazy("book-list")

# class BookDeleteView(DeleteView):
#     model = Book
#     template_name = "books/book_confirm_delete.html"
#     success_url = reverse_lazy("book-list")
