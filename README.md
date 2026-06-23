# Пояснение к билету №2

## Задание
Нужно изучить логику формирования отчёта по категориям в проекте ShopStats, найти неэффективные запросы внутри циклов и предложить более эффективный способ получения агрегированной информации.

## Проблема в исходном коде
В исходном `main/views.py` были две основные проблемы:

1. Выручка считалась внутри цикла по товарам:

```python
for p in Product.objects.all():
    rev = Order.objects.filter(product__category=p.category).aggregate(s=Sum('total'))['s'] or 0
```

2. Остатки считались ручным SQL-запросом внутри цикла по категориям:

```python
for category, revenue in sorted(category_totals.items()):
    with connection.cursor() as cursor:
        cursor.execute("SELECT SUM(stock) FROM main_product WHERE category = %s", [category])
```

Из-за этого количество запросов к базе данных росло вместе с количеством товаров и категорий.

## Исправление
В исправленном варианте агрегирование выполняется на уровне базы данных через Django ORM:

```python
stock_rows = Product.objects.values('category').annotate(stock=Sum('stock'))
revenue_rows = Order.objects.values('product__category').annotate(revenue=Sum('total'))
```

Теперь база сама группирует данные по категориям и считает суммы.

## Что изменено

- Добавлены импорты `Product`, `Order`, `Sum`.
- Убран ручной SQL через `connection.cursor()`.
- Убран цикл с отдельными запросами по товарам.
- Добавлена группировка через `values(...).annotate(...)`.
- Подключён маршрут главной страницы.
- Добавлена миграция для моделей `Product` и `Order`.
- Добавлены тестовые данные для демонстрации работы.

## Проверка

Проверено:

```bash
python manage.py check
python manage.py migrate
```

Результат:

- ошибок Django нет;
- миграции применяются успешно;
- главная страница открывается со статусом `200`;
- после создания тестовых данных страница использует 2 основных агрегирующих SQL-запроса для отчёта.
