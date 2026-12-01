from django.contrib import admin
from .models import Category, Restaurant, Dish, Review

# Register your models here.

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'emoji')


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'cuisine', 'rating', 'delivery_time','is_pure_veg', 'is_open', 'owner')
    search_fields = ('name', 'cuisine')
    list_filter = ('is_open','is_pure_veg', 'cuisine')


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'price', 'is_veg', 'is_available')
    search_fields = ('name',)
    list_filter = ('restaurant', 'is_veg', 'is_available')
    
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('restaurant', 'user', 'rating', 'created_at')
    list_filter = ('restaurant', 'rating')