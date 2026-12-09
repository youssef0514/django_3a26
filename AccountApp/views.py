from django.shortcuts import render
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from AppointmentAPP.forms import AppointmentForm
from AppointmentAPP.models import Appointment
from .models import Patient, Speciality


def home(req,name):
    return HttpResponse(f"Hello {name}!!") #affichage du nom de l'utilisateur dans la page d'accueil


class ListSpecialitiesView(ListView):
    model = Speciality
    template_name = 'accounts/liste.html'
    context_object_name = 'specialities'


class AddSpecialityView(CreateView):
    model = Speciality
    template_name = 'accounts/create_speciality.html'
    fields = ['name']
    success_url = reverse_lazy('specialities')  # Redirect to the list of specialities after successful creation


def detailSpeciality(request, id):
    try:
      speciality=Speciality.objects.get(pk=id) #récupération de la spécialité avec l'id passé en paramètre
      liste_doc=speciality.doctors.all() #récupération de tous les docteurs ayant cette spécialité
    except Speciality.DoesNotExist:
        raise Http404("Speciality does not exist") #si la spécialité n'existe pas, on lève une exception
    return render(request,'accounts/detail_speciality.html',{'spec':speciality,'liste':liste_doc}) #affichage de la spécialité et de la liste des docteurs dans la page detailSpeciality.html

class ListPatientsView(LoginRequiredMixin, ListView):
    model = Patient
    template_name = 'accounts/liste_patients.html'
    context_object_name = 'patients'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Patient.objects.all()
        return Patient.objects.filter(pk=self.request.user.pk)


class MesRdvs(LoginRequiredMixin, ListView):
    model = Appointment
    context_object_name = 'listerendezvous'
    template_name = 'accounts/Rendez-VousByPatient.html'

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs['user_id'])
        if not self.request.user.is_staff and self.request.user.pk != self.patient.pk:
            raise Http404("Patient not found")
        return Appointment.objects.filter(patient=self.patient).select_related('doctor')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        return context


class UpdateRendezvousView(LoginRequiredMixin, UpdateView):
    model = Appointment
    #fields = ['appointment_date', 'reason']
    template_name = 'accounts/modifier_rendezvous.html'
    context_object_name = 'rendezvous'
    form_class = AppointmentForm
    def get_queryset(self):
        queryset = super().get_queryset().filter(
            patient_id=self.kwargs['user_id'],
            status=Appointment.Status.PENDING,
        )
        if not self.request.user.is_staff:
            queryset = queryset.filter(patient_id=self.request.user.pk)
        return queryset

    def get_success_url(self):
        return reverse(
            'rendezvous_patient',
            kwargs={'user_id': self.object.patient_id},
        )


class DeleteAppointmentView(LoginRequiredMixin, DeleteView):
    model = Appointment
    template_name = 'accounts/confirm_rendezvous_delete.html'
    context_object_name = 'rendezvous'

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            patient_id=self.kwargs['user_id'],
            status=Appointment.Status.PENDING,
        )
        if not self.request.user.is_staff:
            queryset = queryset.filter(patient_id=self.request.user.pk)
        return queryset

    def get_success_url(self):
        return reverse(
            'rendezvous_patient',
            kwargs={'user_id': self.object.patient_id},
        )