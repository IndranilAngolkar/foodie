from rest_framework import serializers
from .models import Restaurant, Dish, Review


class DishSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()

    class Meta:
        model = Dish
        fields = ['id', 'name', 'description', 'price', 'image', 'is_veg', 'category']


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()

    class Meta:
        model = Review
        fields = ['id', 'user', 'rating', 'comment', 'created_at']


class RestaurantListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'cuisine', 'rating', 'delivery_time',
                  'cost_for_two', 'offer', 'is_pure_veg', 'image']


class RestaurantDetailSerializer(serializers.ModelSerializer):
    dishes = serializers.SerializerMethodField()
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'description', 'cuisine', 'address', 'rating',
                  'delivery_time', 'cost_for_two', 'offer', 'is_pure_veg',
                  'image', 'dishes', 'reviews']

    def get_dishes(self, obj):
        available = obj.dishes.filter(is_available=True)
        return DishSerializer(available, many=True, context=self.context).data