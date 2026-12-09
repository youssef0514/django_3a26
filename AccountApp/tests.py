from django.test import TestCase

from .models import Doctor, Patient, Speciality, User
from AppointmentAPP.models import Appointment
from datetime import timedelta
from django.utils import timezone


class HomeViewTests(TestCase):
    def test_site_root_redirects_to_patients(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/account/patients/")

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


class PatientsViewTests(TestCase):
    def test_patients_page_displays_patient_details(self):
        patient = Patient.objects.create_user(
            username="patient1",
            password="test-password",
            national_id="12345678",
            phone="87654321",
            birth_date="2000-01-01",
        )
        self.client.force_login(patient)

        response = self.client.get("/account/patients/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "patient1")
        self.assertContains(response, "12345678")
        self.assertContains(response, "87654321")

    def test_patients_page_shows_empty_message(self):
        staff_user = User.objects.create_user(
            username="staff",
            password="test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get("/account/patients/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Aucun patient trouvé.")

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get("/account/patients/")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/account/login/?next=/account/patients/")

    def test_patient_sees_only_their_own_record(self):
        patient = Patient.objects.create_user(
            username="patient-visible",
            password="test-password",
            national_id="62345678",
            phone="37654321",
            birth_date="2000-01-01",
        )
        Patient.objects.create_user(
            username="patient-hidden",
            password="test-password",
            national_id="72345678",
            phone="27654321",
            birth_date="2000-01-01",
        )
        self.client.force_login(patient)

        response = self.client.get("/account/patients/")

        self.assertContains(response, "patient-visible")
        self.assertNotContains(response, "patient-hidden")

    def test_login_redirects_to_patients(self):
        Patient.objects.create_user(
            username="login-patient",
            password="test-password",
            national_id="82345678",
            phone="17654321",
            birth_date="2000-01-01",
        )

        response = self.client.post(
            "/account/login/",
            {"username": "login-patient", "password": "test-password"},
        )

        self.assertRedirects(response, "/account/patients/")

    def test_patient_appointments_route_displays_only_that_patients_appointments(self):
        patient = Patient.objects.create_user(
            username="patient1",
            password="test-password",
            national_id="12345678",
            phone="87654321",
            birth_date="2000-01-01",
        )
        another_patient = Patient.objects.create_user(
            username="patient2",
            password="test-password",
            national_id="12345679",
            phone="87654322",
            birth_date="2000-01-01",
        )
        doctor = Doctor.objects.create(
            username="doctor1",
            license_number="ABC123",
            phone="12345678",
        )
        Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            reason="Consultation",
            appointment_date=timezone.now() + timedelta(days=1),
        )
        Appointment.objects.create(
            patient=another_patient,
            doctor=doctor,
            reason="Autre patient",
            appointment_date=timezone.now() + timedelta(days=2),
        )
        self.client.force_login(patient)

        response = self.client.get(f"/account/patients/{patient.pk}/appointments/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Consultation")
        self.assertContains(response, "doctor1")
        self.assertNotContains(response, "Autre patient")


class AppointmentUpdateViewTests(TestCase):
    def setUp(self):
        self.patient = Patient.objects.create_user(
            username="patient-edit",
            password="test-password",
            national_id="22345678",
            phone="77654321",
            birth_date="2000-01-01",
        )
        self.other_patient = Patient.objects.create_user(
            username="patient-other",
            password="test-password",
            national_id="32345678",
            phone="67654321",
            birth_date="2000-01-01",
        )
        self.doctor = Doctor.objects.create(
            username="doctor-edit",
            license_number="DEF123",
            phone="22345678",
        )
        self.appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            reason="Consultation initiale",
            appointment_date=timezone.now() + timedelta(days=1),
        )
        self.url = f"/account/patients/{self.patient.pk}/appointments/{self.appointment.pk}/edit/"
        self.client.force_login(self.patient)

    def test_pending_appointment_can_be_updated(self):
        response = self.client.post(
            self.url,
            {
                "appointment_date": "2030-01-02 10:00:00",
                "reason": "Nouvelle consultation",
            },
        )

        self.assertRedirects(
            response,
            f"/account/patients/{self.patient.pk}/appointments/",
        )
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.reason, "Nouvelle consultation")
        self.assertEqual(
            self.appointment.appointment_date,
            timezone.datetime(2030, 1, 2, 10, 0, tzinfo=timezone.get_current_timezone()),
        )

    def test_confirmed_appointment_cannot_be_updated(self):
        self.appointment.status = Appointment.Status.CONFIRMED
        self.appointment.save()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 404)

    def test_patient_cannot_update_another_patients_appointment(self):
        self.appointment.patient = self.other_patient
        self.appointment.save()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 404)


class AppointmentDeleteViewTests(TestCase):
    def setUp(self):
        self.patient = Patient.objects.create_user(
            username="patient-delete",
            password="test-password",
            national_id="42345678",
            phone="57654321",
            birth_date="2000-01-01",
        )
        self.other_patient = Patient.objects.create_user(
            username="patient-delete-other",
            password="test-password",
            national_id="52345678",
            phone="47654321",
            birth_date="2000-01-01",
        )
        self.doctor = Doctor.objects.create(
            username="doctor-delete",
            license_number="GHI123",
            phone="32345678",
        )
        self.appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            reason="Rendez-vous à supprimer",
            appointment_date=timezone.now() + timedelta(days=1),
        )
        self.url = (
            f"/account/patients/{self.patient.pk}/appointments/"
            f"{self.appointment.pk}/delete/"
        )
        self.client.force_login(self.patient)

    def test_delete_requires_confirmation_and_post_removes_pending_appointment(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirmer la suppression")
        self.assertTrue(Appointment.objects.filter(pk=self.appointment.pk).exists())

        response = self.client.post(self.url)

        self.assertRedirects(
            response,
            f"/account/patients/{self.patient.pk}/appointments/",
        )
        self.assertFalse(Appointment.objects.filter(pk=self.appointment.pk).exists())

    def test_confirmed_appointment_cannot_be_deleted(self):
        self.appointment.status = Appointment.Status.CONFIRMED
        self.appointment.save()

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Appointment.objects.filter(pk=self.appointment.pk).exists())

    def test_patient_cannot_delete_another_patients_appointment(self):
        self.appointment.patient = self.other_patient
        self.appointment.save()

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Appointment.objects.filter(pk=self.appointment.pk).exists())
