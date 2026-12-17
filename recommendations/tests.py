from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from products.models import Product


class RecommendationTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.enterContext(self.settings(RECOMMENDATION_INDEX=Path(directory.name) / "index.json"))
        self.url = reverse("recommend_api")

    def test_training_preserves_similarity_order_and_excludes_query(self):
        unrelated = Product.objects.create(name="Coffee Grinder")
        source = Product.objects.create(name="Ridge Daypack", description="hiking backpack rain cover")
        similar = Product.objects.create(name="Summit Daypack", description="hiking backpack rain cover")
        call_command("train_recommender", stdout=StringIO())
        result = self.client.get(self.url, {"product": source.name, "top_n": 2}).json()
        self.assertEqual([p["id"] for p in result["results"]], [similar.pk, unrelated.pk])
        self.assertContains(self.client.get(reverse("product_detail", args=[source.pk])), similar.name)

    def test_seed_is_repeatable_and_missing_index_has_category_fallback(self):
        custom = Product.objects.create(name="Custom product")
        for _ in range(2):
            call_command("seed_demo", stdout=StringIO())
        self.assertEqual(Product.objects.count(), 13)
        self.assertTrue(Product.objects.filter(pk=custom.pk).exists())
        result = self.client.get(self.url, {"product": "Ridge Daypack", "top_n": 1}).json()
        self.assertEqual(result["results"][0]["category"], "Trail")

    def test_api_validates_inputs_and_handles_an_empty_catalog(self):
        for params in ({}, {"product": "   "}, {"product": "pack", "top_n": 100}):
            self.assertEqual(self.client.get(self.url, params).status_code, 400)
        self.assertEqual(self.client.get(self.url, {"product": "pack"}).json()["results"], [])
