from django import forms
from .models import Supplier, Product, Delivery

class SupplierForm(forms.ModelForm):
    """Форма для создания/редактирования поставщика."""
    class Meta:
        model = Supplier
        fields = '__all__'  # Используем все поля модели
        widgets = {
            'contract_date': forms.DateInput(attrs={'type': 'date'}),  # HTML5 date picker
            'address': forms.Textarea(attrs={'rows': 3}),  # Текстовое поле с 3 строками
        }

class ProductForm(forms.ModelForm):
    """Форма для создания/редактирования товара."""
    class Meta:
        model = Product
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class DeliveryForm(forms.ModelForm):
    """Форма для создания/редактирования поставки."""
    class Meta:
        model = Delivery
        fields = '__all__'
        widgets = {
            'delivery_date': forms.DateInput(attrs={'type': 'date'}),
            'delivery_time': forms.TimeInput(attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }