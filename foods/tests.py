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
