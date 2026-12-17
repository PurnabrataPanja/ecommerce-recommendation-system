import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from sklearn.feature_extraction.text import TfidfVectorizer

from products.models import Product


class Command(BaseCommand):
    help = "Build the top 20 TF-IDF neighbors for each catalog product."

    def handle(self, *args, **options):
        rows = list(Product.objects.order_by("pk").values_list(
            "pk", "name", "brand", "category", "description"
        ))
        if not rows:
            raise CommandError("Load products before training the index.")
        documents = [" ".join(field or "" for field in row[1:]) for row in rows]
        try:
            vectors = TfidfVectorizer(stop_words="english").fit_transform(documents)
        except ValueError as error:
            raise CommandError(str(error)) from error
        # TF-IDF rows have unit length, so their dot product is cosine similarity.
        transpose = vectors.T.tocsr()
        neighbors = {}
        for i, row in enumerate(rows):
            scores = (vectors[i] @ transpose).tocoo()
            matches = sorted(zip(scores.col, scores.data), key=lambda pair: (-pair[1], pair[0]))
            neighbors[row[0]] = [rows[j][0] for j, _ in matches if j != i][:20]

        path = settings.RECOMMENDATION_INDEX
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as temp:
            try:
                json.dump(neighbors, temp, separators=(",", ":"))
                temp.close()
                os.replace(temp.name, path)
            finally:
                Path(temp.name).unlink(missing_ok=True)
        self.stdout.write(self.style.SUCCESS(f"Indexed {len(rows)} products."))
