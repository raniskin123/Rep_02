from decimal import Decimal
from random import Random

from django.db.models import Sum
from django.shortcuts import render

from .models import Order, Product


DEMO_CATEGORIES = ['Электроника', 'Одежда', 'Книги']


def ensure_demo_data() -> None:
    """Создаёт тестовые товары и заказы только для демонстрации проекта."""
    if Product.objects.exists():
        return

    products = []
    for category_index, category in enumerate(DEMO_CATEGORIES):
        for product_index in range(5):
            products.append(
                Product(
                    name=f'Товар {category_index * 5 + product_index + 1}',
                    category=category,
                    price=Decimal('1000.00') + Decimal(product_index * 100),
                    stock=50 + product_index,
                )
            )
    Product.objects.bulk_create(products)

    saved_products = list(Product.objects.all())
    rng = Random(42)
    orders = []
    for _ in range(80):
        product = rng.choice(saved_products)
        quantity = rng.randint(1, 4)
        orders.append(
            Order(
                product=product,
                quantity=quantity,
                total=product.price * quantity,
            )
        )
    Order.objects.bulk_create(orders)


def dashboard(request):
    ensure_demo_data()

    # Было плохо: для каждого товара и каждой категории выполнялись отдельные запросы.
    # Стало: группировка выполняется на уровне базы данных.
    stock_rows = Product.objects.values('category').annotate(stock=Sum('stock'))
    revenue_rows = Order.objects.values('product__category').annotate(revenue=Sum('total'))

    stock_by_category = {
        row['category']: row['stock'] or 0
        for row in stock_rows
    }
    revenue_by_category = {
        row['product__category']: row['revenue'] or Decimal('0')
        for row in revenue_rows
    }

    categories = sorted(set(stock_by_category) | set(revenue_by_category))
    rows = []
    for category in categories:
        revenue = revenue_by_category.get(category, Decimal('0'))
        rows.append({
            'category': category,
            'revenue': revenue,
            'stock': stock_by_category.get(category, 0),
        })

    total_revenue = sum((row['revenue'] for row in rows), Decimal('0'))

    return render(request, 'shopstats/dashboard.html', {
        'rows': rows,
        'total_revenue': total_revenue,
    })
