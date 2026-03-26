import pytest
from rest_framework.test import APIClient

from .models import Food, FoodCategory


@pytest.mark.django_db
def test_only_categories_with_published_foods_are_returned():
    client = APIClient()

    drinks = FoodCategory.objects.create(name_ru='Напитки', order_id=10)
    bakery = FoodCategory.objects.create(name_ru='Выпечка', order_id=20)

    Food.objects.create(
        category=drinks,
        code=1,
        internal_code=100,
        name_ru='Чай',
        description_ru='Чай 100 гр',
        cost='123.00',
        is_publish=True,
    )

    Food.objects.create(
        category=bakery,
        code=2,
        internal_code=200,
        name_ru='Булочка',
        description_ru='Булочка',
        cost='99.00',
        is_publish=False,
    )

    response = client.get('/api/v1/foods/')

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]['name_ru'] == 'Напитки'


@pytest.mark.django_db
def test_only_published_foods_are_included_inside_category():
    client = APIClient()

    category = FoodCategory.objects.create(name_ru='Напитки', order_id=10)

    Food.objects.create(
        category=category,
        code=1,
        internal_code=100,
        name_ru='Чай',
        description_ru='Чай 100 гр',
        cost='123.00',
        is_publish=True,
    )

    Food.objects.create(
        category=category,
        code=2,
        internal_code=200,
        name_ru='Скрытый кофе',
        description_ru='Не должен попасть в ответ',
        cost='123.00',
        is_publish=False,
    )

    response = client.get('/api/v1/foods/')

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert len(data[0]['foods']) == 1
    assert data[0]['foods'][0]['name_ru'] == 'Чай'


@pytest.mark.django_db
def test_additional_products_are_serialized_as_internal_codes():
    client = APIClient()

    category = FoodCategory.objects.create(name_ru='Напитки', order_id=10)

    tea = Food.objects.create(
        category=category,
        code=1,
        internal_code=100,
        name_ru='Чай',
        description_ru='Чай 100 гр',
        cost='123.00',
        is_publish=True,
    )

    cola = Food.objects.create(
        category=category,
        code=2,
        internal_code=200,
        name_ru='Кофе',
        description_ru='Кофе',
        cost='123.00',
        is_publish=True,
    )

    tea.additional.add(cola)

    response = client.get('/api/v1/foods/')

    assert response.status_code == 200
    data = response.json()

    foods = data[0]['foods']
    tea_data = next(food for food in foods if food['internal_code'] == 100)

    assert tea_data['additional'] == [200]


@pytest.mark.django_db
def test_categories_sorting_by_order_id():
    client = APIClient()

    cat_second = FoodCategory.objects.create(name_ru='Вторая', order_id=20)
    cat_first = FoodCategory.objects.create(name_ru='Первая', order_id=10)

    for cat in [cat_first, cat_second]:
        Food.objects.create(
            category=cat, code=cat.id, internal_code=cat.id * 10,
            name_ru='Блюдо', cost='100.00', is_publish=True
        )

    response = client.get('/api/v1/foods/')
    data = response.json()

    assert data[0]['name_ru'] == 'Первая'
    assert data[1]['name_ru'] == 'Вторая'


@pytest.mark.django_db
def test_empty_database_returns_empty_list():
    client = APIClient()

    response = client.get('/api/v1/foods/')

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.django_db
def test_category_with_all_unpublished_foods_in_hidden():
    client = APIClient()

    category = FoodCategory.objects.create(name_ru='Скрытая категория', order_id=5)
    Food.objects.create(
        category=category, code=55, internal_code=550,
        name_ru='Черновик', cost='100.00', is_publish=False
    )

    response = client.get('/api/v1/foods/')

    assert response.status_code == 200
    assert len(response.json()) == 0
