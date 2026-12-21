from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import Category, Product

DATA = {
    "Electronics": [
        ("Wireless Headphones", "Over-ear Bluetooth headphones with 30-hour battery life and deep bass.", "2499.00", 25),
        ("Smart Watch", "Fitness tracker with heart-rate monitor, sleep tracking and 7-day battery.", "3999.00", 15),
        ("Portable Power Bank 20000mAh", "Fast-charging power bank with dual USB ports.", "1299.00", 40),
        ("Mechanical Keyboard", "RGB backlit mechanical keyboard with blue switches.", "2999.00", 12),
    ],
    "Fashion": [
        ("Classic Denim Jacket", "Slim-fit denim jacket, durable and comfortable for every season.", "1899.00", 20),
        ("Running Shoes", "Lightweight breathable running shoes with cushioned sole.", "2199.00", 30),
        ("Cotton T-Shirt (Pack of 3)", "Soft 100% cotton round-neck t-shirts in assorted colours.", "799.00", 50),
        ("Leather Wallet", "Genuine leather bi-fold wallet with RFID protection.", "699.00", 35),
    ],
    "Home & Kitchen": [
        ("Stainless Steel Water Bottle", "1-litre insulated bottle keeps drinks cold 24h and hot 12h.", "599.00", 60),
        ("Non-Stick Cookware Set", "5-piece non-stick cookware set, induction friendly.", "2799.00", 10),
        ("LED Desk Lamp", "Adjustable desk lamp with 3 colour modes and USB charging port.", "999.00", 22),
        ("Ceramic Coffee Mug Set", "Set of 4 handcrafted ceramic mugs, microwave safe.", "549.00", 45),
    ],
}


class Command(BaseCommand):
    help = "Load sample categories and products"

    def handle(self, *args, **options):
        created = 0
        for cat_name, products in DATA.items():
            category, _ = Category.objects.get_or_create(name=cat_name, defaults={"slug": slugify(cat_name)})
            for name, desc, price, stock in products:
                _, was_created = Product.objects.get_or_create(
                    slug=slugify(name),
                    defaults=dict(category=category, name=name, description=desc,
                                  price=Decimal(price), stock=stock),
                )
                created += was_created
        self.stdout.write(self.style.SUCCESS(f"Seed complete: {created} new products added."))
