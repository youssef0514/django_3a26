from django.urls import path
from .views import *
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('', home, {'name': 'there'}, name='homepage-root'),
    path('home/<str:name>/', home, name='homepage'),
    path('accounts/', ListSpecialitiesView.as_view(), name='accounts'),
    path('specialities/', ListSpecialitiesView.as_view(), name='specialities'),
    path('patients/', ListPatientsView.as_view(), name='patients'),
    path('patients/<int:user_id>/appointments/', MesRdvs.as_view(), name='rendezvous_patient'),
    path('specialities/create/', AddSpecialityView.as_view(), name='create_speciality'),
    path('specialities/<int:id>/', detailSpeciality, name='detail_speciality'),
    path(
        'patients/<int:user_id>/appointments/<int:pk>/edit/',
        UpdateRendezvousView.as_view(),
        name='update_rendezvous',
    ),
    path(
        'patients/<int:user_id>/appointments/<int:pk>/delete/',
        DeleteAppointmentView.as_view(),
        name='delete_rendezvous',
    ),
    path('login/', LoginView.as_view(
        template_name='login_form.html',
    ), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]