from django.urls import path
from .views import *

urlpatterns = [
    path('', home, {'name': 'there'}, name='homepage-root'),
    path('home/<str:name>/', home, name='homepage'),
    path('accounts/', listSpecialities, name='accounts'),
    path('specialities/', listSpecialities, name='specialities'),
    path('specialities/create/', create_speciality, name='create_speciality'),
    path('specialities/<int:id>/', detailSpeciality, name='detail_speciality'),
]