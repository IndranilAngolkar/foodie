from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Profile

# Create your tests here.

User = get_user_model()


class ProfileTests(TestCase):
    def test_profile_requires_login(self):
        resp = self.client.get(reverse('profile'))
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login/', resp.url)

    def test_user_can_save_address(self):
        user = User.objects.create_user('cust', password='pass12345')
        self.client.login(username='cust', password='pass12345')
        self.client.post(reverse('profile'), {'phone': '9999999999', 'address': '12 MG Road'})
        profile = Profile.objects.get(user=user)
        self.assertEqual(profile.address, '12 MG Road')