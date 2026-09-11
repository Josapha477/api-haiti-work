from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from account.models import CustomUser



class TestAuthenticate(TestCase):
    def test_to_create_user(self):
        url = reverse("register")
        response = self.client.post(url, {
            'username': "test",
            'email': "test@gmail.com",
            'password': "test1234",
            'confirm_password': "test1234",
            "role": "freelance",
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("user", response.data)
        self.assertTrue(CustomUser.objects.filter(username="test").exists())

    def test_login_success(self):
        CustomUser.objects.create_user(
            username="test",
            email="test@gmail.com",
            role="freelance",
            password="test1234",
        )
        url = reverse("token_obtain_pair")
        response = self.client.post(
            url,
            {
                "email": "test@gmail.com",
                "password": "test1234"
            }
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)



