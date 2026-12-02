from django.contrib import admin
from .models import Appointment
from django.utils import timezone
from datetime import timedelta

# Register your models here.
#admin.site.register(Appointment) : enregistre mais ne te permet pas de personnaliser l'affichage dans l'interface d'administration
#@admin.register(Appointment) #enregistrement de la classe Appointment dans l'interface d'administration
#class AppointmentAdminPers(admin.ModelAdmin):
 #   list_display = ('reason', 'status', 'appointment_date', 'doctor', 'patient') #affiche les champs dans l'interface d'administration
  #  list_filter = ('status', 'appointment_date', 'doctor', 'patient') #filtre les champs dans l'interface d'administration
   # list_editable = ('status',) #permet de modifier le champ status dans l'interface d'administration
    #admin.site.register(Appointment, AppointmentAdminPers) #enregistrement de la classe AppointmentAdminPers dans l'interface d'administration

class DateAppointmentFilter(admin.SimpleListFilter):
    title = 'Date du rdv'
    parameter_name = 'filter'

    def lookups(self, request, model_admin):
        return [('today', 'Today'), ('upcoming', 'Upcoming app'), ('week', 'This week')]
    def queryset(self, request, queryset):
        today = timezone.now()
        if self.value() == 'today':
            return queryset.filter(appointment_date__date=today.date())
        elif self.value() == 'upcoming':
            return queryset.filter(appointment_date__date__gt=today.date())
        elif self.value() == 'week':
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            return queryset.filter(appointment_date__range=(week_start, week_end))
        return queryset
@admin.action(description='Confirmer les rendez-vous sélectionnés')
def confirm_appointment(modeladmin, request, queryset):
    queryset.update(status='Confirmed')

@admin.register(Appointment) #enregistrement de la classe Appointment dans l'interface d'administration
class AppointmentAdminPers(admin.ModelAdmin):
    actions = [confirm_appointment] #ajoute l'action confirm_appointment dans l'interface d'administration
    list_display = ('reason', 'status', 'appointment_date', 'doctor', 'patient') #affiche les champs dans l'interface d'administration
    list_filter = ('status', 'appointment_date', 'doctor', 'patient',DateAppointmentFilter) #filtre les champs dans l'interface d'administration
    list_editable = ('status',) #permet de modifier le champ status dans l'interface d'administration
    search_fields = ('reason', 'doctor__username', 'patient__username') #permet de rechercher dans les champs reason, doctor et patient
    ordering = ('-appointment_date',) #permet de trier les rendez-vous par date décroissante
    list_per_page = 2 #permet de limiter le nombre de rendez-vous affichés par page
    fieldsets = (
        ('Description',{
            'fields': ('reason', 'prescription', 'status')
        }),
        ("Date + Duration",{
            'fields': ('appointment_date', 'duration_minutes')
        }),
        ("Patients/Doctors",{
          'fields': ('doctor', 'patient')
        }),
        ("plannification",{
            'fields': ('created_at', 'updated_at')
            })
    )
    readonly_fields = ('created_at', 'updated_at') #permet de rendre les champs created_at et updated_at en lecture seule
