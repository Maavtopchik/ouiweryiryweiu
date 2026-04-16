from django.db import models
from django.core.validators import EmailValidator
from django.utils import timezone

class Supplier(models.Model):
    """
    Модель "Поставщик".
    Хранит информацию о компаниях-поставщиках: контакты, рейтинг, дату договора.
    """
    name = models.CharField(max_length=100, verbose_name="Название компании")
    email = models.EmailField(validators=[EmailValidator()], verbose_name="Email")
    website = models.URLField(blank=True, null=True, verbose_name="Сайт")
    contact_person = models.CharField(max_length=100, verbose_name="Контактное лицо")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    address = models.TextField(verbose_name="Адрес")
    rating = models.IntegerField(default=0, verbose_name="Рейтинг (0-100)")
    contract_date = models.DateField(verbose_name="Дата заключения договора")
    
    def __str__(self):
        """Строковое представление объекта (используется в админке и выпадающих списках)"""
        return self.name
    
    class Meta:
        verbose_name = "Поставщик"
        verbose_name_plural = "Поставщики"


class Product(models.Model):
    """
    Модель "Товар".
    Содержит информацию о товарах: название, поставщик, цена, остаток на складе,
    описание, изображения, файлы спецификаций.
    """
    name = models.CharField(max_length=150, verbose_name="Название товара")
    supplier = models.ForeignKey(
        Supplier, 
        on_delete=models.CASCADE,  # При удалении поставщика удаляются все его товары
        related_name='products',   # Обратная связь: supplier.products.all()
        verbose_name="Поставщик"
    )
    price = models.FloatField(verbose_name="Цена за единицу")
    quantity = models.IntegerField(default=0, verbose_name="Количество на складе")
    description = models.TextField(blank=True, verbose_name="Описание")
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="Изображение")
    file_spec = models.FileField(upload_to='specs/', blank=True, null=True, verbose_name="Спецификация")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"


class Delivery(models.Model):
    """
    Модель "Поставка".
    Фиксирует каждую поставку товара: количество, дату/время, общую стоимость,
    файл накладной, примечания.
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='deliveries',
        verbose_name="Товар"
    )
    quantity_delivered = models.IntegerField(verbose_name="Количество поставки")
    delivery_date = models.DateField(verbose_name="Дата поставки")
    delivery_time = models.TimeField(verbose_name="Время поставки")
    created_datetime = models.DateTimeField(default=timezone.now, verbose_name="Дата и время записи")
    total_cost = models.FloatField(verbose_name="Общая стоимость")
    invoice_file = models.FileField(upload_to='invoices/', blank=True, null=True, verbose_name="Накладная")
    notes = models.TextField(blank=True, verbose_name="Примечания")
    
    def __str__(self):
        return f"Поставка {self.product.name} от {self.delivery_date}"
    
    class Meta:
        verbose_name = "Поставка"
        verbose_name_plural = "Поставки"
        ordering = ['-delivery_date']  # Сортировка по убыванию даты (свежие сверху)