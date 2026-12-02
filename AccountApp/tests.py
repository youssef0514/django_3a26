from django.test import TestCase

from .models import Speciality


class HomeViewTests(TestCase):
    def test_home_page_loads_without_name(self):
        response = self.client.get("/account/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hello there!!")

    def test_home_page_accepts_a_name(self):
        response = self.client.get("/account/home/Ali/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hello Ali!!")


class SpecialitiesViewTests(TestCase):
    def test_specialities_page_displays_seeded_specialities(self):
        response = self.client.get("/account/specialities/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Créer une spécialité")
        for name in ("Cardiologie", "Dermatologie", "Pédiatrie"):
            self.assertContains(response, name)

    def test_create_speciality_saves_and_redirects(self):
        response = self.client.post(
            "/account/specialities/create/",
            {"name": "Neurologie"},
        )

        self.assertRedirects(response, "/account/specialities/")
        self.assertTrue(Speciality.objects.filter(name="Neurologie").exists())
