from django.db.models import Prefetch
from rest_framework.generics import ListAPIView

from .models import Food, FoodCategory
from .serializers import FoodListSerializer


class FoodListView(ListAPIView):
    """
    Возвращает список категорий блюд с вложенными блюдами.

    В ответ попадают только опубликованные блюда (is_publish=True).
    Категории без опубликованных блюд в выборку не включаются.
    """

    serializer_class = FoodListSerializer

    def get_queryset(self):
        published_foods = Food.objects.filter(is_publish=True).prefetch_related(
            'additional'
        )

        return (
            FoodCategory.objects.filter(food__is_publish=True)
            .prefetch_related(Prefetch('food', queryset=published_foods))
            .distinct()
            .order_by('order_id', 'id')
        )
