from django.contrib.auth.hashers import make_password
from django.db import migrations


# UD6.3c - Usuario administrador inicial
def crear_admin(apps, schema_editor):
    MyUser = apps.get_model('usuarios', 'MyUser')
    MyUser.objects.create(
        email='admin@vigia.local',
        password=make_password('Vigia-2026'),
        is_staff=True,
        is_active=True,
        is_superuser=True,
    )


# UD6.3c - Deshace el usuario administrador inicial
def borrar_admin(apps, schema_editor):
    apps.get_model('usuarios', 'MyUser').objects.filter(email='admin@vigia.local').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('usuarios', '0002_remove_myuser_first_name_remove_myuser_last_name'),
    ]

    operations = [
        migrations.RunPython(crear_admin, borrar_admin),
    ]