from django.test import TestCase
from django.urls import reverse
from account.models import CustomUser
from api.models.project import Project
from rest_framework import status


class TestCreateProject(TestCase):

    def test_create_project_client(self):
        url1 = reverse("token_obtain_pair")
        self.user = self.client.post(url1, {
            'email': "kiki@gmail.com",
            'password': "kikikoko",
        })

        url2 = reverse("project")
        response =  self.client.post(url2, {
            "title": "mon project haha !!!!",
            "description": "un grand project avec beaucoup d'empleurs qui ressemble a de la passion avce une inemeite alicinante.",
            "category": 1,
            "budget_min": 1000,
            "budget_max": 1500,
            "hourly_rate": 1000.70,
            "deadline": 10/11/2026,
            "skills": [1],
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
