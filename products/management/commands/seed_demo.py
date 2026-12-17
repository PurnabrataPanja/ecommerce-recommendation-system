from django.core.management.base import BaseCommand
from django.db import transaction

from products.models import Product


# Original, fictional products grouped to demonstrate content similarity.
CATALOG = [
    ("Ridge Daypack", "Trail", "2499", "Lightweight hiking backpack with a rain cover and padded shoulder straps."),
    ("Summit Daypack", "Trail", "3199", "A hiking backpack with padded straps, a rain cover and an internal water sleeve."),
    ("Field Bottle", "Trail", "899", "Insulated steel water bottle for long hikes."),
    ("Trail Flask", "Trail", "1099", "A compact insulated steel flask for hot drinks on hikes."),
    ("Studio Headphones", "Audio", "4499", "Over-ear wired headphones with soft cushions for studio monitoring."),
    ("Reference Headphones", "Audio", "6499", "Closed-back studio headphones with replaceable cushions and a detachable cable."),
    ("Pocket Speaker", "Audio", "1799", "Portable wireless speaker with a compact case."),
    ("Travel Speaker", "Audio", "2399", "Water-resistant wireless speaker for travel with a woven carrying loop."),
    ("Pour-over Brewer", "Coffee", "1499", "Ceramic pour-over coffee brewer for paper filters."),
    ("Travel Dripper", "Coffee", "999", "Portable pour-over coffee dripper for paper filters."),
    ("Burr Grinder", "Coffee", "2899", "Manual coffee grinder with adjustable steel burrs."),
    ("Compact Grinder", "Coffee", "1899", "Travel coffee grinder with adjustable ceramic burrs."),
]


class Command(BaseCommand):
    help = "Add missing demo products while preserving existing catalog data."

    @transaction.atomic
    def handle(self, *args, **options):
        created = 0
        for name, category, price, description in CATALOG:
            if not Product.objects.filter(name=name, brand="ShopSmart Editions").exists():
                Product.objects.create(name=name, brand="ShopSmart Editions", category=category,
                                       price=price, description=description)
                created += 1
        self.stdout.write(f"Added {created} demo products.")
