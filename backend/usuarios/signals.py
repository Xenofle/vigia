from django.db.models.signals import post_save
from django.dispatch import receiver

from billing.models import Cliente
from usuarios.models import MyUser


# UD6.5 - Al dar de alta un usuario se crea su cliente correspondiente
@receiver(post_save, sender=MyUser)
def crear_cliente_para_usuario(sender, instance, created, **kwargs):
    # Solo al crear: post_save salta también en cada modificación
    if not created:
        return

    Cliente.objects.create(
        email=instance.email,
        nombre=instance.email.split('@')[0],
        apellidos='',
        # El NIF real lo completa administración; aquí solo un valor provisional
        # porque el campo es único y no puede repetirse entre usuarios
        nif='PENDIENTE-' + str(instance.pk),
    )