from django.test import TestCase
from django.urls import reverse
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
