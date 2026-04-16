from django.shortcuts import render, redirect
from django.db.models import Sum, Avg, Max, Min
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Supplier, Product, Delivery
from .forms import SupplierForm, ProductForm, DeliveryForm

def index(request):
    """
    Главная страница.
    Собирает всю статистику и список всех объектов для отображения.
    """
    context = {}
    
    # Базовая статистика
    context['suppliers_count'] = Supplier.objects.count()
    context['products_count'] = Product.objects.count()
    context['deliveries_count'] = Delivery.objects.count()
    
    # Общая стоимость склада (сумма price * quantity по всем товарам)
    products_all = Product.objects.all()
    total_inventory_value = sum(p.price * p.quantity for p in products_all)
    context['total_inventory_value'] = total_inventory_value
    
    # Агрегации по ценам товаров
    context['avg_product_price'] = Product.objects.aggregate(Avg('price'))['price__avg']
    context['max_product_price'] = Product.objects.aggregate(Max('price'))['price__max']
    context['min_product_price'] = Product.objects.aggregate(Min('price'))['price__min']
    
    # Полные списки для отображения в таблицах
    context['all_suppliers'] = Supplier.objects.all()
    context['all_products'] = Product.objects.select_related('supplier').all()
    context['all_deliveries'] = Delivery.objects.select_related('product__supplier').all()
    
    return render(request, 'core/index.html', context)


def ajax_search(request):
    """
    Обработчик AJAX-запросов для всех поисковых форм.
    Возвращает JSON с HTML-фрагментом результата.
    """
    
    # ===================== ЗАПРОС 1: Поставщики товара =====================
    if request.GET.get('search_product'):
        product_name = request.GET.get('product_name', '').strip()
        if product_name:
            suppliers = Supplier.objects.filter(products__name__icontains=product_name).distinct()
            if suppliers.exists():
                html = '<h4>Поставщики товара:</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Компания</th><th>Email</th><th>Телефон</th></tr></thead><tbody>'
                for s in suppliers:
                    html += f'<tr><td>{s.name}</td><td>{s.email}</td><td>{s.phone}</td></tr>'
                html += '</tbody></table>'
            else:
                html = f'<p>Поставщики для товара "{product_name}" не найдены.</p>'
            return JsonResponse({'html': html})
    
    # ===================== ЗАПРОС 2: Товары в ценовом диапазоне =====================
    if request.GET.get('search_price'):
        min_price = request.GET.get('min_price', '')
        max_price = request.GET.get('max_price', '')
        if min_price and max_price:
            try:
                products = Product.objects.filter(
                    price__gte=float(min_price),
                    price__lte=float(max_price)
                ).select_related('supplier')
                if products.exists():
                    html = f'<h4>Товары от {min_price} до {max_price} руб.:</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Поставщик</th><th>Цена</th><th>Количество</th></tr></thead><tbody>'
                    for p in products:
                        html += f'<tr><td>{p.name}</td><td>{p.supplier.name}</td><td>{p.price:.2f} руб.</td><td>{p.quantity} шт.</td></tr>'
                    html += '</tbody></table>'
                else:
                    html = f'<p>Товары в диапазоне от {min_price} до {max_price} руб. не найдены.</p>'
                return JsonResponse({'html': html})
            except ValueError:
                return JsonResponse({'html': '<p>Ошибка: введите корректные числа</p>'})
    
    # ===================== ЗАПРОС 3: Поставки за дату =====================
    if request.GET.get('search_delivery_date'):
        delivery_date = request.GET.get('delivery_date', '')
        if delivery_date:
            deliveries = Delivery.objects.filter(delivery_date=delivery_date).select_related('product__supplier')
            if deliveries.exists():
                html = f'<h4>Поставки за {delivery_date}:</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Поставщик</th><th>Количество</th><th>Стоимость</th></tr></thead><tbody>'
                for d in deliveries:
                    html += f'<tr><td>{d.product.name}</td><td>{d.product.supplier.name}</td><td>{d.quantity_delivered} шт.</td><td>{d.total_cost:.2f} руб.</td></tr>'
                html += '</tbody></table>'
            else:
                html = f'<p>Поставки за {delivery_date} не найдены.</p>'
            return JsonResponse({'html': html})
    
    # ===================== ЗАПРОС 4: Поставки за период =====================
    if request.GET.get('search_period'):
        start_date = request.GET.get('start_date', '')
        end_date = request.GET.get('end_date', '')
        if start_date and end_date:
            deliveries = Delivery.objects.filter(delivery_date__range=[start_date, end_date]).select_related('product__supplier')
            total_sum = deliveries.aggregate(total=Sum('total_cost'))['total'] or 0
            if deliveries.exists():
                html = f'<h4>Поставки с {start_date} по {end_date}:</h4><p><strong>Общая сумма: {total_sum:.2f} руб.</strong></p><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Поставщик</th><th>Количество</th><th>Стоимость</th><th>Дата</th></tr></thead><tbody>'
                for d in deliveries:
                    html += f'<tr><td>{d.product.name}</td><td>{d.product.supplier.name}</td><td>{d.quantity_delivered} шт.</td><td>{d.total_cost:.2f} руб.</td><td>{d.delivery_date}</td></tr>'
                html += '</tbody></table>'
            else:
                html = f'<p>Поставки с {start_date} по {end_date} не найдены.</p>'
            return JsonResponse({'html': html})
    
    # ===================== ЗАПРОС 5: Поставщики по email =====================
    if request.GET.get('search_email'):
        email = request.GET.get('email', '').strip()
        if email:
            suppliers = Supplier.objects.filter(email__icontains=email)
            if suppliers.exists():
                html = f'<h4>Поставщики с email содержащим "{email}":</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Компания</th><th>Email</th><th>Телефон</th></tr></thead><tbody>'
                for s in suppliers:
                    html += f'<tr><td>{s.name}</td><td>{s.email}</td><td>{s.phone}</td></tr>'
                html += '</tbody></table>'
            else:
                html = f'<p>Поставщики с email "{email}" не найдены.</p>'
            return JsonResponse({'html': html})
    
    # ===================== ЗАПРОС 6: Анализ поставщика =====================
    if request.GET.get('analyze_supplier'):
        supplier_name = request.GET.get('supplier_name', '').strip()
        if supplier_name:
            products = Product.objects.filter(supplier__name__icontains=supplier_name)
            total_stock = sum(p.price * p.quantity for p in products)
            if products.exists():
                html = f'<h4>Товары поставщика "{supplier_name}":</h4><p><strong>Общая стоимость на складе: {total_stock:.2f} руб.</strong></p><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Цена</th><th>Количество</th><th>Стоимость</th></tr></thead><tbody>'
                for p in products:
                    html += f'<tr><td>{p.name}</td><td>{p.price:.2f} руб.</td><td>{p.quantity} шт.</td><td>{p.price * p.quantity:.2f} руб.</td></tr>'
                html += '</tbody></table>'
            else:
                html = f'<p>Товары поставщика "{supplier_name}" не найдены.</p>'
            return JsonResponse({'html': html})
    
    # ===================== ЗАПРОС 7: Поставки дороже суммы =====================
    if request.GET.get('search_min_cost'):
        min_cost = request.GET.get('min_cost', '')
        if min_cost:
            try:
                deliveries = Delivery.objects.filter(total_cost__gte=float(min_cost)).select_related('product__supplier')
                if deliveries.exists():
                    html = f'<h4>Поставки дороже {min_cost} руб.:</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Поставщик</th><th>Количество</th><th>Стоимость</th></tr></thead><tbody>'
                    for d in deliveries:
                        html += f'<tr><td>{d.product.name}</td><td>{d.product.supplier.name}</td><td>{d.quantity_delivered} шт.</td><td>{d.total_cost:.2f} руб.</td></tr>'
                    html += '</tbody></table>'
                else:
                    html = f'<p>Поставки дороже {min_cost} руб. не найдены.</p>'
                return JsonResponse({'html': html})
            except ValueError:
                return JsonResponse({'html': '<p>Ошибка: введите корректное число</p>'})
    
    # ===================== ЗАПРОС 8: Товары по остатку =====================
    if request.GET.get('search_quantity'):
        min_quantity = request.GET.get('min_quantity', '')
        max_quantity = request.GET.get('max_quantity', '')
        if min_quantity and max_quantity:
            try:
                products = Product.objects.filter(
                    quantity__gte=int(min_quantity), 
                    quantity__lte=int(max_quantity)
                ).select_related('supplier')
                if products.exists():
                    html = f'<h4>Товары с остатком от {min_quantity} до {max_quantity} шт.:</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Поставщик</th><th>Количество</th><th>Цена</th></tr></thead><tbody>'
                    for p in products:
                        html += f'<tr><td>{p.name}</td><td>{p.supplier.name}</td><td>{p.quantity} шт.</td><td>{p.price:.2f} руб.</td></tr>'
                    html += '</tbody></table>'
                else:
                    html = f'<p>Товары с остатком от {min_quantity} до {max_quantity} шт. не найдены.</p>'
                return JsonResponse({'html': html})
            except ValueError:
                return JsonResponse({'html': '<p>Ошибка: введите корректные числа</p>'})
    
    # ===================== СЛОЖНЫЙ ПОИСК (товар + поставщик) =====================
    if request.GET.get('complex_search'):
        product_name = request.GET.get('product_name', '').strip()
        supplier_name = request.GET.get('supplier_name', '').strip()
        products = Product.objects.select_related('supplier')
        if product_name:
            products = products.filter(name__icontains=product_name)
        if supplier_name:
            products = products.filter(supplier__name__icontains=supplier_name)
        if products.exists():
            html = '<h4>Результат сложного поиска:</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Поставщик</th><th>Цена</th><th>Количество</th></tr></thead><tbody>'
            for p in products:
                html += f'<tr><td>{p.name}</td><td>{p.supplier.name}</td><td>{p.price:.2f} руб.</td><td>{p.quantity} шт.</td></tr>'
            html += f'</tbody></table><p><strong>Найдено: {products.count()}</strong></p>'
        else:
            html = '<p>Товары не найдены.</p>'
        return JsonResponse({'html': html})
    
    # ===================== ПОСТАВКИ ЗА ПЕРИОД С ПОСТАВЩИКОМ =====================
    if request.GET.get('search_delivery_by_supplier'):
        start_date = request.GET.get('start_date', '')
        end_date = request.GET.get('end_date', '')
        if start_date and end_date:
            deliveries = Delivery.objects.filter(delivery_date__range=[start_date, end_date]).select_related('product__supplier')
            if deliveries.exists():
                html = f'<h4>Поставки с {start_date} по {end_date}:</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Поставщик</th><th>Количество</th><th>Стоимость</th><th>Дата</th></tr></thead><tbody>'
                for d in deliveries:
                    html += f'<tr><td>{d.product.name}</td><td>{d.product.supplier.name}</td><td>{d.quantity_delivered} шт.</td><td>{d.total_cost:.2f} руб.</td><td>{d.delivery_date}</td></tr>'
                html += '</tbody></table>'
            else:
                html = '<p>Поставки не найдены.</p>'
            return JsonResponse({'html': html})
    
    # ===================== АКТИВНЫЕ ТОВАРЫ ОТ ПОСТАВЩИКОВ С РЕЙТИНГОМ ВЫШЕ =====================
    if request.GET.get('search_supplier_rating'):
        min_rating = request.GET.get('min_rating', '')
        if min_rating:
            try:
                products = Product.objects.filter(
                    is_active=True, 
                    supplier__rating__gte=int(min_rating)
                ).select_related('supplier')
                if products.exists():
                    html = f'<h4>Активные товары от поставщиков с рейтингом >= {min_rating}:</h4><table border="1" cellpadding="5"><thead><tr bgcolor="#f0f0f0"><th>Товар</th><th>Поставщик</th><th>Рейтинг</th><th>Цена</th></tr></thead><tbody>'
                    for p in products:
                        html += f'<tr><td>{p.name}</td><td>{p.supplier.name}</td><td>{p.supplier.rating}</td><td>{p.price:.2f} руб.</td></tr>'
                    html += '</tbody></table>'
                else:
                    html = '<p>Товары не найдены.</p>'
                return JsonResponse({'html': html})
            except ValueError:
                return JsonResponse({'html': '<p>Ошибка: введите корректное число</p>'})
    
    return JsonResponse({'html': '<p>Неверные параметры запроса</p>'})


def supplier_list(request):
    """Страница со списком всех поставщиков."""
    suppliers = Supplier.objects.all()
    return render(request, 'core/supplier_list.html', {'suppliers': suppliers})


@csrf_exempt
def supplier_create(request):
    """AJAX-обработчик создания нового поставщика."""
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Поставщик добавлен'})
        else:
            return JsonResponse({'success': False, 'error': str(form.errors)})
    return JsonResponse({'success': False, 'error': 'Неверный метод'})


def product_list(request):
    """Страница со списком всех товаров."""
    products = Product.objects.select_related('supplier').all()
    return render(request, 'core/product_list.html', {'products': products})


@csrf_exempt
def product_create(request):
    """AJAX-обработчик создания нового товара с поддержкой файлов."""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Товар добавлен'})
        else:
            return JsonResponse({'success': False, 'error': str(form.errors)})
    return JsonResponse({'success': False, 'error': 'Неверный метод'})


def delivery_list(request):
    """Страница со списком всех поставок."""
    deliveries = Delivery.objects.select_related('product__supplier').all()
    return render(request, 'core/delivery_list.html', {'deliveries': deliveries})


def delivery_create(request):
    """
    Обработчик создания поставки.
    При добавлении поставки автоматически увеличивает количество товара на складе.
    """
    if request.method == 'POST':
        try:
            product_id = request.POST.get('product')
            quantity = int(request.POST.get('quantity_delivered'))
            delivery_date = request.POST.get('delivery_date')
            delivery_time = request.POST.get('delivery_time')
            total_cost = float(request.POST.get('total_cost'))
            notes = request.POST.get('notes', '')
            
            product = Product.objects.get(id=product_id)
            
            Delivery.objects.create(
                product=product,
                quantity_delivered=quantity,
                delivery_date=delivery_date,
                delivery_time=delivery_time,
                total_cost=total_cost,
                notes=notes
            )
            
            product.quantity += quantity
            product.save()
            
            return HttpResponse("""
                <html>
                <body>
                    <h2>Поставка успешно добавлена!</h2>
                    <a href="/">Вернуться на главную</a>
                    <script>window.location.href = '/';</script>
                </body>
                </html>
            """)
        except Exception as e:
            return HttpResponse(f"""
                <html>
                <body>
                    <h2>Ошибка: {str(e)}</h2>
                    <a href="/">Вернуться на главную</a>
                </body>
                </html>
            """)
    
    return HttpResponse('<h2>Неверный метод</h2><a href="/">На главную</a>')