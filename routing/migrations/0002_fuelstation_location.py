import django.contrib.gis.db.models.fields
from django.contrib.postgres.operations import CreateExtension
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("routing", "0001_initial"),
    ]

    operations = [
        CreateExtension("postgis"),
        migrations.AddField(
            model_name="fuelstation",
            name="location",
            field=django.contrib.gis.db.models.fields.PointField(
                geography=True,
                null=True,
                srid=4326,
            ),
        ),
        migrations.RemoveIndex(
            model_name="fuelstation",
            name="routing_fue_lat_5fdb4a_idx",
        ),
    ]
