from django.db import migrations, models
from django.db.models import Count, Min, Sum


def combine_duplicate_lines(apps, schema_editor):
    items = apps.get_model("cart", "CartItem").objects.using(schema_editor.connection.alias)
    groups = list(items.values("user_id", "product_id").annotate(
        count=Count("id"), first=Min("id"), total=Sum("quantity")
    ).filter(count__gt=1))
    for group in groups:
        lines = items.filter(user_id=group["user_id"], product_id=group["product_id"])
        lines.filter(pk=group["first"]).update(quantity=group["total"])
        lines.exclude(pk=group["first"]).delete()


class Migration(migrations.Migration):
    dependencies = [("cart", "0001_initial")]
    operations = [
        migrations.RunPython(combine_duplicate_lines, migrations.RunPython.noop),
        migrations.AddConstraint("cartitem", models.UniqueConstraint(
            fields=["user", "product"], name="unique_cart_item"
        )),
    ]
