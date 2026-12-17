import difflib
import json
from functools import lru_cache

from django.conf import settings
from django.db.models import Case, IntegerField, Value, When

from products.models import Product


@lru_cache(maxsize=1)
def _read_index(path, modified_ns):
    # The modification timestamp invalidates each worker's cache after retraining.
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def recommend_product(product, limit):
    path = settings.RECOMMENDATION_INDEX
    try:
        neighbors = _read_index(path, path.stat().st_mtime_ns)
    except FileNotFoundError:
        neighbors = {}

    ranked_ids = neighbors.get(str(product.pk), [])[:limit]
    products = Product.objects.in_bulk(ranked_ids)
    ranked = [products[pk] for pk in ranked_ids if pk in products]
    if len(ranked) < limit:
        rules = []
        if product.category:
            rules.append(When(category=product.category, then=Value(0)))
            rules.append(When(category__istartswith=product.category.split(">")[0].strip(), then=Value(1)))
        if product.brand:
            rules.append(When(brand=product.brand, then=Value(2)))
        others = Product.objects.exclude(pk__in=[product.pk, *ranked_ids]).annotate(
            priority=Case(*rules, default=Value(3), output_field=IntegerField())
        ).order_by("priority", "-rating", "pk")
        ranked.extend(others[:limit - len(ranked)])
    return ranked


def recommend_by_name(name, limit):
    catalog = Product.objects.order_by("pk")
    product = catalog.filter(name__iexact=name).first() or catalog.filter(name__icontains=name).first()
    if product is None:
        matches = difflib.get_close_matches(name, catalog.values_list("name", flat=True), n=1, cutoff=0.4)
        if matches:
            product = catalog.filter(name=matches[0]).first()
    return recommend_product(product, limit) if product else []
