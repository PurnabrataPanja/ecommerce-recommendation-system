from django.test import TestCase
from django.core.management import call_command, CommandError
from django.urls import reverse
from pathlib import Path
from tempfile import TemporaryDirectory
from .models import Product


class CatalogFilterTests(TestCase):
    def test_price_and_category_filters_compose_and_invalid_prices_are_ignored(self):
        Product.objects.create(name="Trail Bottle", price="19.95", category="Trail")
        Product.objects.create(name="Trail Pack", price="39.95", category="Trail")
        Product.objects.create(name="Desk Lamp", price="19.95", category="Office")
        response = self.client.get(reverse("product_list"), {
            "category": "Trail", "min_price": "Infinity", "max_price": "19.95"
        })
        self.assertContains(response, "Trail Bottle")
        self.assertNotContains(response, "Trail Pack")
        self.assertNotContains(response, "Desk Lamp")


class CatalogImportTests(TestCase):
    def test_replace_requires_opt_in_and_rolls_back_partial_imports(self):
        original = Product.objects.create(name="Original")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.csv"
            path.write_text("name,price\nValid,12.99\nInvalid,broken\n", encoding="utf-8")
            with self.assertRaisesMessage(CommandError, "--replace"):
                call_command("load_products", file=path)
            with self.assertRaisesMessage(CommandError, "line 3"):
                call_command("load_products", file=path, replace=True)
            self.assertEqual(list(Product.objects.values_list("pk", flat=True)), [original.pk])
            path.write_text("name,price\nNew product,12.99\n", encoding="utf-8")
            call_command("load_products", file=path, replace=True)
            self.assertEqual(Product.objects.get().name, "New product")
