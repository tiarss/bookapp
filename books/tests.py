from django.test import TestCase
from django.urls import reverse
from datetime import date
from books.models import Book


class BookSoftDeleteTests(TestCase):
    def test_delete_marks_book_as_deleted(self):
        book = Book.objects.create(
            title="Soft Delete Book",
            summary="Test summary",
            isbn="9781234567890",
            published_date=date(2026, 1, 1),
        )

        book.delete()

        self.assertEqual(Book.objects.count(), 0)
        self.assertEqual(Book.all_objects.count(), 1)

        deleted_book = Book.all_objects.get(pk=book.pk)
        self.assertTrue(deleted_book.is_deleted)
        self.assertIsNotNone(deleted_book.deleted_at)

    def test_queryset_delete_soft_deletes_records(self):
        book = Book.objects.create(
            title="Bulk Soft Delete Book",
            summary="Test summary",
            isbn="9781234567891",
            published_date=date(2026, 1, 2),
        )

        Book.objects.filter(pk=book.pk).delete()

        self.assertEqual(Book.objects.count(), 0)
        self.assertEqual(Book.all_objects.filter(is_deleted=True).count(), 1)

    def test_restore_returns_book_to_default_queryset(self):
        book = Book.objects.create(
            title="Restore Soft Delete Book",
            summary="Test summary",
            isbn="9781234567892",
            published_date=date(2026, 1, 3),
        )

        book.delete()
        book.restore()

        self.assertEqual(Book.objects.count(), 1)
        restored_book = Book.objects.get(pk=book.pk)
        self.assertFalse(restored_book.is_deleted)
        self.assertIsNone(restored_book.deleted_at)


class BookSoftDeleteViewTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="View Soft Delete Book",
            summary="Test summary",
            isbn="9781234567893",
            published_date=date(2026, 1, 4),
        )

    def test_delete_view_soft_deletes_book(self):
        response = self.client.post(reverse("book-delete", args=[self.book.pk]))

        self.assertEqual(response.status_code, 302)
        deleted_book = Book.all_objects.get(pk=self.book.pk)
        self.assertTrue(deleted_book.is_deleted)
