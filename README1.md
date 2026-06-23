# ShopStats — решённый билет №2

## Тема
Оптимизация агрегации данных в Django-проекте.

## Что было исправлено
В исходном проекте отчёт по категориям формировался неэффективно:

1. Выручка считалась внутри цикла по товарам.
2. Остатки товаров считались отдельным SQL-запросом внутри цикла по категориям.
3. В `views.py` не были импортированы модели `Product` и `Order`.
4. В `main/urls.py` не был подключён маршрут главной страницы.

## Как исправлено
В `main/views.py` расчёты перенесены на уровень базы данных:

```python
stock_rows = Product.objects.values('category').annotate(stock=Sum('stock'))
revenue_rows = Order.objects.values('product__category').annotate(revenue=Sum('total'))
```

Теперь количество SQL-запросов не растёт вместе с числом категорий и товаров.

## Запуск

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8021
```

Откройте:

```text
http://127.0.0.1:8021/
```

## Проверка

```bash
python manage.py check
python manage.py migrate
```

Главная страница должна открываться и показывать таблицу категорий, выручку и остатки.
