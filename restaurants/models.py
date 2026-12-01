from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=100)
    emoji = models.CharField(max_length=4, blank=True, default='🍽️')

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Restaurant(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    cuisine = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0)
    image = models.ImageField(upload_to='restaurants/', blank=True, null=True)
    is_open = models.BooleanField(default=True)
    delivery_time = models.PositiveIntegerField(default=30, help_text='Minutes')
    cost_for_two = models.PositiveIntegerField(default=300)
    offer = models.CharField(max_length=100, blank=True, help_text='e.g. 50% OFF up to ₹100')
    is_pure_veg = models.BooleanField(default=False)
    
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='restaurants',
    )

    def __str__(self):
        return self.name
    
    def update_rating(self):
        avg = self.reviews.aggregate(avg=Avg('rating'))['avg']
        self.rating = round(avg, 1) if avg else 0
        self.save(update_fields=['rating'])


class Dish(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='dishes')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=7, decimal_places=2)
    image = models.ImageField(upload_to='dishes/', blank=True, null=True)
    is_veg = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.restaurant.name}"
    
class Review(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('restaurant', 'user')
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.restaurant.update_rating()

    def delete(self, *args, **kwargs):
        restaurant = self.restaurant
        super().delete(*args, **kwargs)
        restaurant.update_rating()

    def __str__(self):
        return f"{self.user.username} - {self.restaurant.name} ({self.rating}★)"