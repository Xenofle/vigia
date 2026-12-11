from django.db import models


# UD6.4 - Modelo abstracto con los datos personales
class Persona(models.Model):
    nombre = models.CharField(verbose_name='Nombre', max_length=128)
    apellidos = models.CharField(verbose_name='Apellidos', max_length=256)

    class Meta:
        abstract = True


# UD6.4 - Modelo abstracto con los datos de localización
class Ubicacion(models.Model):
    direccion = models.CharField(verbose_name='Dirección', max_length=256)
    codigo_postal = models.CharField(verbose_name='Código postal', max_length=5)
    ciudad = models.CharField(verbose_name='Ciudad', max_length=256)

    class Meta:
        abstract = True


# UD6.4 - Modelo abstracto para marcar un registro como activo
class Activo(models.Model):
    activo = models.BooleanField(verbose_name='Activo', default=True)

    class Meta:
        abstract = True


# UD6.4 - Modelo abstracto para marcar un registro como publicado
class Publicado(models.Model):
    publicado = models.BooleanField(verbose_name='Publicado', default=False)

    class Meta:
        abstract = True


# UD6.4 - Modelo abstracto para marcar un registro como válido
class Valido(models.Model):
    valido = models.BooleanField(verbose_name='Válido', default=False)

    class Meta:
        abstract = True


# UD6.4 - Modelo abstracto con las fechas de alta y última modificación
class AuditFields(models.Model):
    create_date = models.DateTimeField(verbose_name='Fecha de alta', auto_now_add=True)
    update_date = models.DateTimeField(verbose_name='Última modificación', auto_now=True)

    class Meta:
        abstract = True