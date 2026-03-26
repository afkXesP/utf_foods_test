from django.contrib import admin

from .models import Food, FoodCategory


@admin.register(FoodCategory)
class FoodCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_ru', 'order_id')
    search_fields = ('name_ru', 'name_en', 'name_ch')
    ordering = ('order_id', 'id')


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name_ru',
        'category',
        'internal_code',
        'code',
        'cost',
        'is_publish',
    )
    list_filter = ('category', 'is_publish', 'is_vegan', 'is_special')
    search_fields = ('name_ru', 'name_en', 'name_ch', 'internal_code', 'code')
    filter_horizontal = ('additional',)
