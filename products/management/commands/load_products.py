import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from products.models import Product


class Command(BaseCommand):
    help = "Load products from CSV file"

    def add_arguments(self, parser):
        parser.add_argument("--file", type=Path, default=Path("data/products.csv"))
        parser.add_argument("--replace", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        if Product.objects.exists() and not options["replace"]:
            raise CommandError("Catalog already contains products. Use --replace to replace it.")
        try:
            source = Path(options["file"]).open(newline="", encoding="utf-8-sig")
        except OSError as error:
            raise CommandError(f"Cannot open catalog CSV: {error}") from error
        with source as csvfile:
            reader = csv.DictReader(csvfile)
            if "name" not in (reader.fieldnames or []):
                raise CommandError("CSV must include a name column.")
            Product.objects.all().delete()
            count = 0
            for row in reader:
                if not (row["name"] or "").strip():
                    raise CommandError(f"Missing product name on line {reader.line_num}.")
                try:
                    review_count = Decimal(row.get("review_count") or "0")
                    if not review_count.is_finite() or review_count != review_count.to_integral_value():
                        raise ValueError
                except (InvalidOperation, ValueError) as error:
                    raise CommandError(f"Invalid review count on line {reader.line_num}.") from error

                product = Product(
                    name=row.get("name"),
                    brand=row.get("brand"),
                    category=row.get("category"),
                    description=row.get("description"),
                    image_url=row.get("image_url"),
                    rating=row.get("rating") or 0,
                    review_count=review_count,
                    price=row.get("price") or "0.00",
                )
                try:
                    product.full_clean()
                except ValidationError as error:
                    raise CommandError(f"Invalid product on line {reader.line_num}: {error}") from error
                product.save()
                count += 1
            if not count:
                raise CommandError("CSV contains no product rows.")

        self.stdout.write(self.style.SUCCESS("Products loaded successfully!"))
