from django.contrib import admin
from .models import Supplier, Product, Delivery

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    """Настройка отображения модели Supplier в админ-панели Django."""
    list_display = ('id', 'name', 'email', 'phone', 'rating', 'contract_date')  # Какие поля показывать
    list_filter = ('rating', 'contract_date')  # Фильтры справа
    search_fields = ('name', 'email', 'contact_person')  # Поля для поиска

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Настройка отображения модели Product в админ-панели."""
    list_display = ('id', 'name', 'supplier', 'price', 'quantity', 'is_active')
    list_filter = ('is_active', 'supplier')
    search_fields = ('name', 'description')

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    """Настройка отображения модели Delivery в админ-панели."""
    list_display = ('id', 'product', 'quantity_delivered', 'delivery_date', 'total_cost')
    list_filter = ('delivery_date',)
    search_fields = ('product__name', 'notes')  # Поиск по связанному полю (product.name)