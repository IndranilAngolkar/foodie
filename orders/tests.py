from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from orders.models import CartItem, Order, OrderItem
from restaurants.models import Dish, Restaurant, Review

# Create your tests here.

User = get_user_model()


class FoodieTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user('owner', password='pass12345')
        self.customer = User.objects.create_user('cust', password='pass12345')
        self.r1 = Restaurant.objects.create(name='R1', cuisine='Indian', address='A', owner=self.owner)
        self.r2 = Restaurant.objects.create(name='R2', cuisine='Italian', address='B')
        self.d1 = Dish.objects.create(restaurant=self.r1, name='D1', price=Decimal('100'))
        self.d2 = Dish.objects.create(restaurant=self.r2, name='D2', price=Decimal('200'))

    def test_add_to_cart_requires_login(self):
        resp = self.client.post(reverse('add_to_cart', args=[self.d1.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login/', resp.url)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_cart_allows_only_one_restaurant(self):
        self.client.login(username='cust', password='pass12345')
        self.client.post(reverse('add_to_cart', args=[self.d1.pk]))
        self.client.post(reverse('add_to_cart', args=[self.d2.pk]))
        self.assertEqual(CartItem.objects.filter(user=self.customer).count(), 1)

    def test_review_only_after_delivery(self):
        order = Order.objects.create(
            user=self.customer, restaurant=self.r1, address='X',
            phone='9999999999', total=Decimal('100'), status='placed',
        )
        self.client.login(username='cust', password='pass12345')
        url = reverse('add_review', args=[self.r1.pk])

        self.client.post(url, {'rating': 5, 'comment': 'Great'})
        self.assertEqual(Review.objects.count(), 0)

        order.status = 'delivered'
        order.save()
        self.client.post(url, {'rating': 5, 'comment': 'Great'})
        self.assertEqual(Review.objects.count(), 1)

        self.r1.refresh_from_db()
        self.assertEqual(self.r1.rating, Decimal('5.0'))

    def test_dashboard_blocked_for_customers(self):
        self.client.login(username='cust', password='pass12345')
        resp = self.client.get(reverse('dashboard'))
        self.assertRedirects(resp, reverse('home'))

    def test_dashboard_open_for_owner(self):
        self.client.login(username='owner', password='pass12345')
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        
    def test_reorder_fills_cart_with_available_dishes(self):
        order = Order.objects.create(
            user=self.customer, restaurant=self.r1, address='X',
            phone='9999999999', total=Decimal('100'), status='delivered',
        )
        OrderItem.objects.create(order=order, dish=self.d1, dish_name='D1',
                                 price=Decimal('100'), quantity=2)
        self.client.login(username='cust', password='pass12345')

        self.client.post(reverse('reorder', args=[order.pk]))

        item = CartItem.objects.get(user=self.customer)
        self.assertEqual(item.dish, self.d1)
        self.assertEqual(item.quantity, 2)