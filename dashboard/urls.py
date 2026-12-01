from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('order/<int:order_id>/update/', views.update_status, name='update_status'),
    path('menu/', views.menu, name='dashboard_menu'),
    path('menu/add/', views.dish_add, name='dish_add'),
    path('menu/<int:pk>/edit/', views.dish_edit, name='dish_edit'),
    path('menu/<int:pk>/toggle/', views.dish_toggle, name='dish_toggle'),
    path('menu/<int:pk>/delete/', views.dish_delete, name='dish_delete'),
]