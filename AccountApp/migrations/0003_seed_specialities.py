from django.db import migrations


SPECIALITY_NAMES = ("Cardiologie", "Dermatologie", "Pédiatrie")


def create_specialities(apps, schema_editor):
    speciality_model = apps.get_model("AccountApp", "Speciality")
    database = schema_editor.connection.alias

    for name in SPECIALITY_NAMES:
        speciality_model.objects.using(database).get_or_create(name=name)


class Migration(migrations.Migration):

    dependencies = [
        ("AccountApp", "0002_alter_doctor_options_alter_patient_options_and_more"),
    ]

    operations = [
        migrations.RunPython(create_specialities, migrations.RunPython.noop),
    ]
