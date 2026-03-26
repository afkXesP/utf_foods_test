# UTF.tech Backend Test Task

Тестовое задание для позиции backend-разработчика на стеке **Django + Django REST Framework**.

## Описание

Реализован API endpoint:

```http
GET /api/v1/foods/
```

Endpoint возвращает список категорий блюд с вложенными блюдами в формате JSON.

### Бизнес-правила

- В ответ попадают **только блюда**, у которых `is_publish=True`;
- Категории, в которых **нет опубликованных блюд**, в выборку **не включаются**;
- Поле `additional` возвращается как список `internal_code` связанных блюд.

---

## Стек

- Python 3.12+
- Django
- Django REST Framework
- SQLite
- pytest
- pytest-django
- Ruff
- drf-spectacular

---

## Структура проекта

```text
utf_foods_test/
├── utf_foods_test/
├── foods/
├── manage.py
├── requirements.txt
├── pytest.ini
├── pyproject.toml
└── README.md
```

---

## Установка и запуск

### 1. Клонировать репозиторий

```bash
git clone https://github.com/afkXesP/utf_foods_test.git
cd utf_foods_test
```

### 2. Создать и активировать виртуальное окружение

#### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Создать файл окружения
```bash
    cp .env_example .env
```

### 5. Применить миграции

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Запустить сервер

```bash
python manage.py runserver
```

После запуска API будет доступно по адресу:

```text
http://127.0.0.1:8000/api/v1/foods/
```

---

## Пример ответа API

```json
[
  {
    "id": 1,
    "name_ru": "Напитки",
    "name_en": null,
    "name_ch": null,
    "order_id": 10,
    "foods": [
      {
        "internal_code": 100,
        "code": 1,
        "name_ru": "Чай",
        "description_ru": "Чай 100 гр",
        "description_en": null,
        "description_ch": null,
        "is_vegan": false,
        "is_special": false,
        "cost": "123.00",
        "additional": [200]
      }
    ]
  }
]
```

---

## Реализация

Для решения использован **Django ORM**.

### Логика выборки

- Категории отбираются по наличию хотя бы одного опубликованного блюда;
- Во вложенный список `foods` попадают **только опубликованные блюда**;
- Для оптимизации количества SQL-запросов используется `Prefetch`;
- Связь `additional` предварительно подгружается через `prefetch_related`.

### Основной queryset

```python
published_foods = Food.objects.filter(
    is_publish=True
).prefetch_related('additional')

FoodCategory.objects.filter(food__is_publish=True).prefetch_related(
    Prefetch('food', queryset=published_foods)
).distinct()
```

---

## Тесты

В проекте добавлены тесты на:

- исключение категорий без опубликованных блюд;
- включение только опубликованных блюд во вложенный список `foods`;
- корректную сериализацию поля `additional`.

### Запуск тестов

```bash
pytest
```

---

## Проверка качества кода

Для проверки и форматирования кода используется **Ruff**.

### Проверка

```bash
ruff check .
```

### Автоисправление

```bash
ruff check . --fix
```

### Форматирование

```bash
ruff format .
```

---

## Django Admin

Для удобства проверки в проекте подключена Django admin.

### Создание суперпользователя

```bash
python manage.py createsuperuser
```

После этого админка будет доступна по адресу:

```text
http://127.0.0.1:8000/admin/
```

---

## OpenAPI / Swagger

После запуска проекта документация будет доступна по адресам:

### OpenAPI schema

```text
http://127.0.0.1:8000/api/schema/
```

### Swagger UI

```text
http://127.0.0.1:8000/api/docs/
```
