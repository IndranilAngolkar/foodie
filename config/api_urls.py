from django.urls import path
from restaurants.api_views import RestaurantListAPI, RestaurantDetailAPI
from orders.api_views import MyOrdersAPI

urlpatterns = [
    path('restaurants/', RestaurantListAPI.as_view(), name='api_restaurants'),
    path('restaurants/<int:pk>/', RestaurantDetailAPI.as_view(), name='api_restaurant_detail'),
    path('my-orders/', MyOrdersAPI.as_view(), name='api_my_orders'),
]