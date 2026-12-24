from django.db import models
from django.urls import reverse
from datetime import datetime
from decimal import Decimal
from django.contrib import admin
from django.contrib.auth.models import User   # Импорт модели пользователя


class Blog(models.Model):
    """Модель статей блога психологического центра «Пси-Эксперт» (Лекция 9)"""
    
    title = models.CharField(
        max_length=200,
        verbose_name="Заголовок статьи"
    )
    
    description = models.TextField(
        verbose_name="Краткое содержание"
    )
    
    content = models.TextField(
        verbose_name="Полное содержание"
    )

    # Новое поле для загрузки изображения
    image = models.FileField(
        upload_to='blog_images/',           # Папка внутри media
        default='temp.jpg',                 # Изображение по умолчанию
        verbose_name="Изображение статьи"
    )
    
    posted = models.DateTimeField(
        default=datetime.now,           # текущая дата и время по умолчанию
        db_index=True,                  # индекс для ускорения поиска по дате
        verbose_name="Опубликована"
    )
    
    author = models.ForeignKey(
        User, 
        null=True,           # Разрешаем NULL в базе (для старых статей)
        blank=True,          # Разрешаем оставлять поле пустым в формах
        on_delete=models.SET_NULL,   # Если автора удалят — поле станет NULL
        verbose_name="Автор статьи"
    )

    def __str__(self):
        """Метод строкового представления объекта"""
        return self.title
    
    def get_absolute_url(self):
        """Возвращает URL для конкретной статьи (удобно для ссылок)"""
        return reverse('blog_detail', kwargs={'pk': self.pk}) 
    
    class Meta:
        verbose_name = "Статья блога"           # Название в единственном числе в админке
        verbose_name_plural = "Статьи блога"    # Название во множественном числе
        ordering = ['-posted']                  # Сортировка по дате публикации (новые сверху)

admin.site.register(Blog)   # Регистрируем модель в админке (лекция 8 + 9)

class Comment(models.Model):
    """Модель комментариев к статьям блога"""
    
    post = models.ForeignKey(
        Blog, 
        on_delete=models.CASCADE, 
        related_name='comments', 
        verbose_name="Статья"
    )
    
    author = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        verbose_name="Автор комментария"
    )
    
    text = models.TextField(verbose_name="Текст комментария")
    
    date = models.DateTimeField(
        default=datetime.now, 
        verbose_name="Дата комментария"
    )
    
    def __str__(self):
        return f"{self.author} - {self.post.title[:30]}..."
    
    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ['-date']   # Новые комментарии сверху


class Category(models.Model):
    """Категория информационного каталога услуг центра (лабораторная 10)"""

    name = models.CharField(
        max_length=200,
        verbose_name="Название категории"
    )
    description = models.TextField(
        verbose_name="Описание"
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория каталога"
        verbose_name_plural = "Категории каталога"
        ordering = ['name']


class CatalogItem(models.Model):
    """Элемент каталога — услуга психологического центра"""

    name = models.CharField(
        max_length=200,
        verbose_name="Название"
    )
    short_description = models.TextField(
        verbose_name="Краткое описание"
    )
    full_description = models.TextField(
        verbose_name="Полное описание"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Цена"
    )
    image = models.FileField(
        upload_to='catalog_images/',
        verbose_name="Ссылка на картинку"
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        verbose_name="Категория"
    )

    def __str__(self):
        return self.name

    @property
    def price_display(self):
        """Цена для страницы каталога. Ноль — бесплатная услуга."""
        if self.price == 0:
            return "Бесплатно"
        amount = int(self.price) if self.price == self.price.to_integral() else self.price
        text = f"{amount:,}".replace(",", " ")
        return f"{text} ₽"

    class Meta:
        verbose_name = "Элемент каталога"
        verbose_name_plural = "Элементы каталога"
        ordering = ['name']


admin.site.register(Category)
admin.site.register(CatalogItem)


class News(models.Model):
    """Новость организации"""

    title = models.CharField(max_length=200, verbose_name="Заголовок")
    description = models.TextField(verbose_name="Краткий текст")
    content = models.TextField(verbose_name="Полный текст")
    posted = models.DateTimeField(
        default=datetime.now,
        db_index=True,
        verbose_name="Дата публикации",
    )
    image = models.FileField(
        upload_to="news_images/",
        blank=True,
        verbose_name="Изображение",
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Новость"
        verbose_name_plural = "Новости"
        ordering = ["-posted"]


class Order(models.Model):
    """Заказ клиента. Статус cart — текущая корзина."""

    STATUS_CART = "cart"
    STATUS_NEW = "new"
    STATUS_PROGRESS = "in_progress"
    STATUS_DONE = "done"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_CART, "Корзина"),
        (STATUS_NEW, "Новый"),
        (STATUS_PROGRESS, "В работе"),
        (STATUS_DONE, "Выполнен"),
        (STATUS_CANCELLED, "Отменён"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Клиент")
    created = models.DateTimeField(default=datetime.now, verbose_name="Создан")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CART,
        verbose_name="Статус",
    )
    comment = models.TextField(blank=True, verbose_name="Комментарий клиента")

    def __str__(self):
        return f"Заказ №{self.pk} — {self.user.username}"

    @property
    def total(self):
        amount = sum((line.price * line.quantity for line in self.items.all()), Decimal("0"))
        return amount

    @property
    def total_display(self):
        return format_money(self.total)

    @property
    def status_label(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created"]


class OrderItem(models.Model):
    """Строка заказа"""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заказ",
    )
    service = models.ForeignKey(
        CatalogItem,
        on_delete=models.PROTECT,
        verbose_name="Услуга",
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")

    def __str__(self):
        return f"{self.service.name} × {self.quantity}"

    @property
    def line_total(self):
        return self.price * self.quantity

    @property
    def line_total_display(self):
        return format_money(self.line_total)

    @property
    def price_display(self):
        return format_money(self.price)


def format_money(value):
    if value is None or value == 0:
        return "Бесплатно"
    amount = int(value) if value == value.to_integral() else value
    text = f"{amount:,}".replace(",", " ")
    return f"{text} ₽"


admin.site.register(News)
admin.site.register(Order)
admin.site.register(OrderItem)


class ContactMessage(models.Model):
    """Обращение с формы на странице «Контакты»"""

    name = models.CharField(max_length=80, verbose_name="Имя")
    email = models.EmailField(verbose_name="E-mail")
    text = models.TextField(verbose_name="Сообщение")
    created = models.DateTimeField(default=datetime.now, verbose_name="Создано")

    def __str__(self):
        return f"{self.name}: {self.text[:40]}"

    class Meta:
        verbose_name = "Обращение"
        verbose_name_plural = "Обращения"
        ordering = ["-created"]


class SiteRules(models.Model):
    """Актуальные правила общения на сайте"""

    text = models.TextField(verbose_name="Текст правил")
    updated = models.DateTimeField(default=datetime.now, verbose_name="Обновлены")

    def __str__(self):
        return "Правила сайта"

    class Meta:
        verbose_name = "Правила сайта"
        verbose_name_plural = "Правила сайта"


admin.site.register(ContactMessage)
admin.site.register(SiteRules)