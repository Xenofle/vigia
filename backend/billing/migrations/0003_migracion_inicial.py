from django.db import migrations


# UD6.3a - Datos iniciales de los tipos y tramos de impuesto
def crear_impuestos(apps, schema_editor):
    TipoImpuesto = apps.get_model('billing', 'TipoImpuesto')
    TramoImpuesto = apps.get_model('billing', 'TramoImpuesto')

    tramos = {
        'IVA': ['0', '4', '10', '21'],
        'IRPF': ['9.5', '12', '15', '18.5', '22.5', '24.5'],
    }

    for nombre, porcentajes in tramos.items():
        tipo = TipoImpuesto.objects.create(nombre=nombre)
        for porcentaje in porcentajes:
            TramoImpuesto.objects.create(tipo=tipo, porcentaje=porcentaje)


# UD6.3a - Deshace los datos iniciales de impuestos
def borrar_impuestos(apps, schema_editor):
    apps.get_model('billing', 'TramoImpuesto').objects.all().delete()
    apps.get_model('billing', 'TipoImpuesto').objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0002_tipoimpuesto_tramoimpuesto_factura_irpf_factura_iva'),
    ]

    operations = [
        migrations.RunPython(crear_impuestos, borrar_impuestos),
    ]