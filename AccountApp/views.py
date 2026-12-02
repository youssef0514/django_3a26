from django.shortcuts import redirect, render
from django.http import Http404, HttpResponse

from .forms import SpecialityForm
from .models import Speciality

# Create your views here.
def home(req,name):
    return HttpResponse(f"Hello {name}!!") #affichage du nom de l'utilisateur dans la page d'accueil

def listSpecialities(request):
    liste=Speciality.objects.all() #récupération de toutes les spécialités
    return render(request,'accounts/liste.html',{'specialities':liste}) #affichage de la liste des spécialités dans la page listSpecialities.html


def create_speciality(request):
    if request.method == "POST":
        form = SpecialityForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("specialities")
    else:
        form = SpecialityForm()

    return render(request, "accounts/create_speciality.html", {"form": form})


def detailSpeciality(request, id):
    try:
      speciality=Speciality.objects.get(pk=id) #récupération de la spécialité avec l'id passé en paramètre
      liste_doc=speciality.doctors.all() #récupération de tous les docteurs ayant cette spécialité
    except Speciality.DoesNotExist:
        raise Http404("Speciality does not exist") #si la spécialité n'existe pas, on lève une exception
    return render(request,'accounts/detail_speciality.html',{'spec':speciality,'liste':liste_doc}) #affichage de la spécialité et de la liste des docteurs dans la page detailSpeciality.html