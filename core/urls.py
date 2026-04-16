# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Главная страница
    path('', views.index, name='index'),
    
    # AJAX-эндпоинт для всех поисковых запросов
    path('ajax/search/', views.ajax_search, name='ajax_search'),
    
    # CRUD для поставщиков
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('suppliers/add/', views.supplier_create, name='supplier_add'),
    
    # CRUD для товаров
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.product_create, name='product_add'),
    
    # CRUD для поставок
    path('deliveries/', views.delivery_list, name='delivery_list'),
    path('deliveries/add/', views.delivery_create, name='delivery_add'),
]