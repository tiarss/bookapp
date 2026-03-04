from django.db import models
from django.utils import timezone


class SoftDeleteQuerySet(models.QuerySet):
    def delete(self):
        return super().update(is_deleted=True, deleted_at=timezone.now())

    def hard_delete(self):
        return super().delete()


class SoftDeleteManager(models.Manager.from_queryset(SoftDeleteQuerySet)):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class AllObjectsManager(models.Manager.from_queryset(SoftDeleteQuerySet)):
    pass


class SoftDeleteModel(models.Model):
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = AllObjectsManager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        if self.is_deleted:
            return

        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at"])

    def restore(self):
        if not self.is_deleted:
            return

        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at"])

    def hard_delete(self, using=None, keep_parents=False):
        return super().delete(using=using, keep_parents=keep_parents)

class Author(models.Model):
    name = models.CharField(max_length=100)
    biography = models.TextField(blank=True, null=True)
    birth_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return self.name

class Brand(models.Model):
    name = models.CharField(max_length=100)
    country = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Book(SoftDeleteModel):
    title = models.CharField(max_length=200)
    summary = models.TextField(
        max_length=1000,
        help_text="Ringkasan singkat buku"
    )
    isbn = models.CharField('ISBN', max_length=13, unique=True)

    # One to Many → Author
    author = models.ForeignKey(
        Author,
        on_delete=models.RESTRICT,
        null=True,
        related_name='books'
    )

    # One to Many → Brand
    brand = models.ForeignKey(
        Brand,
        on_delete=models.RESTRICT,
        null=True,
        related_name='books'
    )

    # Many to Many → Category
    categories = models.ManyToManyField(
        Category,
        related_name='books'
    )

    published_date = models.DateField()

    def get_all(self):
        return Book.all_objects.filter(is_deleted=True)

    def __str__(self):
        return self.title
