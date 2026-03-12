"""
Management command: python manage.py seed_data
Populates the database with realistic sample data for all models.
"""

import random
from decimal import Decimal
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from django.contrib.auth import get_user_model

from apps.products.models import Category, Product
from apps.orders.models import Order, OrderItem
from apps.payments.models import Payment
from apps.reviews.models import Review
from apps.wishlists.models import Wishlist
from apps.promotions.models import PromoCode
from apps.users.models import Address

User = get_user_model()


# ─── Sample data ───────────────────────────────────────────────────────────────

CATEGORIES = [
    ("Earrings",  "earrings",  "Traditional and modern earrings for every occasion"),
    ("Necklaces", "necklaces", "Beautiful necklaces from everyday wear to bridal"),
    ("Rings",     "rings",     "Elegant rings in gold, silver, and oxidized finish"),
    ("Bracelets", "bracelets", "Charm bracelets, bangles, and more"),
    ("Bangles",   "bangles",   "Vibrant glass, metal, and lac bangles"),
    ("Anklets",   "anklets",   "Delicate and statement anklets"),
    ("Bridal Set","bridal-set","Complete bridal jewelry sets"),
    ("Hair Pins", "hair-pins", "Decorative hair accessories and pins"),
]

PRODUCTS = [
    # (name, category_slug, price, discount_price, material, occasion, stock, featured, new_arrival, description)
    ("Gold Plated Jhumka Earrings", "earrings", 850, 650, "gold_plated", "festive", 45, True, False,
     "Classic bell-shaped jhumkas with intricate filigree work. Perfect for festive occasions and traditional wear."),
    ("Pearl Drop Earrings", "earrings", 990, 750, "pearl", "party", 30, False, True,
     "Elegant freshwater pearl drop earrings with gold plated hooks. Timeless and sophisticated."),
    ("Oxidized Silver Chandbali", "earrings", 680, None, "oxidized", "festive", 20, True, False,
     "Traditional chandbali earrings in oxidized silver finish with mirror work detailing."),
    ("Stone Studded Stud Earrings", "earrings", 450, 380, "stone", "casual", 60, False, True,
     "Minimalist stone studded studs available in multiple colors. Great for everyday wear."),
    ("Gold Plated Layered Necklace", "necklaces", 1250, 999, "gold_plated", "party", 25, True, False,
     "Multi-layered gold plated necklace with delicate chain links and pendant charms."),
    ("Oxidized Tribal Necklace", "necklaces", 1100, None, "oxidized", "festive", 18, False, False,
     "Bold tribal-inspired oxidized necklace with geometric patterns and embedded stones."),
    ("Pearl Choker Necklace", "necklaces", 1450, 1150, "pearl", "bridal", 12, True, True,
     "Luxurious pearl choker with double strand design, perfect for bridal wear."),
    ("Silver Temple Necklace", "necklaces", 2200, 1800, "silver", "bridal", 8, True, False,
     "Handcrafted pure silver temple necklace with goddess motifs and ruby accents."),
    ("Gold Plated Midi Ring", "rings", 350, 280, "gold_plated", "casual", 50, False, True,
     "Dainty gold plated midi ring with floral motif. Stack your way!"),
    ("Oxidized Adjustable Ring", "rings", 290, None, "oxidized", "casual", 75, False, True,
     "Adjustable oxidized ring with tribal patterns. One size fits all."),
    ("Stone Cocktail Ring", "rings", 650, 520, "stone", "party", 22, True, False,
     "Statement cocktail ring with oversized colored stone in gold plated mount."),
    ("Silver Toe Ring Set", "rings", 480, 380, "silver", "casual", 35, False, True,
     "Set of 2 adjustable silver toe rings with delicate leaf motifs."),
    ("Gold Plated Charm Bracelet", "bracelets", 780, 620, "gold_plated", "casual", 40, True, True,
     "Delightful charm bracelet with 12 unique charms — stars, hearts, flowers, and more."),
    ("Pearl Tennis Bracelet", "bracelets", 1100, 880, "pearl", "party", 15, False, False,
     "Classic pearl tennis bracelet with alternating freshwater pearls and rhodium plating."),
    ("Oxidized Cuff Bracelet", "bracelets", 590, None, "oxidized", "festive", 28, True, False,
     "Wide oxidized cuff bracelet with intricate peacock motif. A bold statement piece."),
    ("Lac Bangle Set (12 pcs)", "bangles", 450, 350, "other", "festive", 55, False, False,
     "Vibrant lac bangles in traditional red and gold. Set of 12 matching bangles."),
    ("Glass Bangle Set (24 pcs)", "bangles", 280, None, "other", "festive", 80, False, True,
     "Colorful glass bangles in assorted colors. Perfect for festivals and celebrations."),
    ("Gold Plated Kadha Bangle", "bangles", 950, 780, "gold_plated", "bridal", 20, True, False,
     "Heavy gold plated kadha-style bangle with meenakari work. Ideal for weddings."),
    ("Silver Anklet with Bells", "anklets", 650, 520, "silver", "casual", 33, False, True,
     "Delicate silver anklet with tiny jingling bells. Traditional and charming."),
    ("Gold Plated Payal Anklet", "anklets", 880, 720, "gold_plated", "festive", 25, True, False,
     "Beautiful gold plated payal with intricate link design and charm drops."),
    ("Oxidized Anklet Pair", "anklets", 420, None, "oxidized", "casual", 45, False, True,
     "Pair of matching oxidized anklets with tribal motifs. Sold as a set of two."),
    ("Bridal Jewelry Full Set", "bridal-set", 8500, 6999, "gold_plated", "bridal", 10, True, False,
     "Complete bridal set including necklace, earrings, maang tikka, bangles, and nose pin. Gold plated with kundan work."),
    ("Silver Bridal Choker Set", "bridal-set", 12000, 9999, "silver", "bridal", 5, True, False,
     "Premium pure silver bridal choker set with matching earrings and maang tikka. Handcrafted by artisans."),
    ("Oxidized Bridal Maang Tikka Set", "bridal-set", 3200, 2599, "oxidized", "bridal", 12, False, True,
     "Gorgeous oxidized bridal maang tikka with matching earrings and nose ring."),
    ("Gold Plated Floral Hair Pin Set", "hair-pins", 480, 380, "gold_plated", "party", 60, False, True,
     "Set of 6 floral hair pins in gold plated finish. Great for bridal and party hairstyles."),
    ("Pearl Hair Clip", "hair-pins", 320, None, "pearl", "casual", 40, False, False,
     "Elegant pearl-embellished hair clip with satin bow. Perfect for formal occasions."),
    ("Oxidized Juda Pin", "hair-pins", 390, 310, "oxidized", "festive", 35, True, False,
     "Traditional oxidized juda pin for bun hairstyles. Intricate peacock design."),
    ("Kundan Maang Tikka", "hair-pins", 750, 599, "gold_plated", "bridal", 18, True, False,
     "Stunning kundan maang tikka with cascading pearl drops. A must-have for brides."),
]

USERS = [
    # (first_name, last_name, email, phone, role)
    ("Admin",     "Shajkotha", "admin@shajkotha.com",  "01700000000", "admin"),
    ("Fatema",    "Begum",    "fatema@example.com",   "01711111111", "customer"),
    ("Sabrina",   "Islam",    "sabrina@example.com",  "01722222222", "customer"),
    ("Nusrat",   "Jahan",    "nusrat@example.com",   "01733333333", "customer"),
    ("Rabeya",   "Akter",    "rabeya@example.com",   "01744444444", "customer"),
    ("Sumaiya",  "Khan",     "sumaiya@example.com",  "01755555555", "customer"),
]

PROMO_CODES = [
    # (code, description, type, value, min_order, max_uses)
    ("WELCOME10",  "10% off for new customers",           "percentage", 10,   0,    100),
    ("EID2026",    "20% off for Eid celebration",         "percentage", 20,   500,  200),
    ("FLAT100",    "৳100 off on orders above ৳999",       "fixed",      100,  999,  None),
    ("BRIDAL25",   "25% off on all bridal jewelry",       "percentage", 25,   2000, 50),
    ("FREESHIP",   "৳60 off — free shipping promo",      "fixed",      60,   0,    500),
]

REVIEWS_TEXT = [
    "Absolutely love this! The quality is amazing and it looks exactly like the picture. Will definitely order again.",
    "Great value for money. Nice product for the price. Packaging was also very good.",
    "Beautiful piece! My favourite purchase this month. Everyone complimented me at the wedding.",
    "Good but slightly small. The design is gorgeous but it was a bit smaller than I expected. Still beautiful.",
    "Perfect gift! Bought this for my sister and she absolutely loved it. Fast delivery too.",
    "Decent quality for the price. The colour is nice but the finish could be better.",
    "Stunning! Wore this to a party and received so many compliments. Highly recommend.",
    "Just as described. Exactly what I ordered. Good quality and reasonable price.",
    "Love the packaging! The product came beautifully packed. Great as a gift. The jewelry itself is lovely.",
    "Happy with my purchase. The earrings are light and comfortable to wear all day.",
]


class Command(BaseCommand):
    help = "Seed the database with sample data for all models"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Clear existing data before seeding")

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write(self.style.WARNING("Clearing existing data..."))
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            Payment.objects.all().delete()
            Review.objects.all().delete()
            Wishlist.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            PromoCode.objects.all().delete()
            Address.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS("Cleared."))

        # 1. Categories
        self.stdout.write("Creating categories...")
        cat_map = {}
        for name, slug, desc in CATEGORIES:
            cat, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={"name": name, "description": desc, "is_active": True},
            )
            cat_map[slug] = cat
        self.stdout.write(self.style.SUCCESS(f"  {len(cat_map)} categories ready."))

        # 2. Products
        self.stdout.write("Creating products...")
        product_list = []
        for (name, cat_slug, price, disc_price, material, occasion,
             stock, featured, new_arrival, description) in PRODUCTS:
            slug = slugify(name)
            prod, _ = Product.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "category": cat_map.get(cat_slug),
                    "price": Decimal(str(price)),
                    "discount_price": Decimal(str(disc_price)) if disc_price else None,
                    "material": material,
                    "occasion": occasion,
                    "stock_quantity": stock,
                    "is_featured": featured,
                    "is_new_arrival": new_arrival,
                    "description": description,
                    "care_instructions": "Store in a cool dry place. Avoid contact with water and perfumes. Wipe with a soft cloth after use.",
                    "is_active": True,
                },
            )
            product_list.append(prod)
        self.stdout.write(self.style.SUCCESS(f"  {len(product_list)} products ready."))

        # 3. Promo Codes
        self.stdout.write("Creating promo codes...")
        for code, desc, dtype, value, min_order, max_uses in PROMO_CODES:
            PromoCode.objects.get_or_create(
                code=code,
                defaults={
                    "description": desc,
                    "discount_type": dtype,
                    "discount_value": Decimal(str(value)),
                    "min_order_amount": Decimal(str(min_order)),
                    "max_uses": max_uses,
                    "is_active": True,
                    "valid_from": timezone.now(),
                    "valid_until": timezone.now() + timedelta(days=365),
                },
            )
        self.stdout.write(self.style.SUCCESS(f"  {len(PROMO_CODES)} promo codes ready."))

        # 4. Customer users
        self.stdout.write("Creating customer users...")
        user_list = []
        for first, last, email, phone, role in USERS:
            if not User.objects.filter(email=email).exists():
                user = User.objects.create_user(
                    email=email,
                    password="password123",
                    first_name=first,
                    last_name=last,
                    phone=phone,
                    role=role,
                )
                user_list.append(user)
                # Add an address for each user
                Address.objects.create(
                    user=user,
                    full_name=f"{first} {last}",
                    phone=phone,
                    street=f"{random.randint(1,99)}/{random.randint(1,9)}, Mirpur Road",
                    city="Dhaka",
                    district="Dhaka",
                    postal_code="1216",
                    is_default=True,
                )
            else:
                user_list.append(User.objects.get(email=email))
        self.stdout.write(self.style.SUCCESS(f"  {len(user_list)} customers ready."))

        # 5. Orders + OrderItems + Payments
        self.stdout.write("Creating orders...")
        statuses = ["pending", "confirmed", "processing", "shipped", "delivered", "delivered", "delivered"]
        payment_methods = ["cod", "bkash", "nagad", "cod", "bkash"]
        orders_created = 0
        for i, user in enumerate(user_list):
            # 2-4 orders per user
            for j in range(random.randint(2, 4)):
                # Pick 1-3 random products
                chosen = random.sample(product_list, random.randint(1, 3))
                items_data = [(p, random.randint(1, 3)) for p in chosen]
                subtotal = sum(
                    (p.discount_price or p.price) * qty for p, qty in items_data
                )
                shipping = Decimal("0") if subtotal >= 999 else Decimal("60")
                total = subtotal + shipping
                status = random.choice(statuses)
                order = Order.objects.create(
                    user=user,
                    shipping_full_name=f"{user.first_name} {user.last_name}",
                    shipping_phone=user.phone or "01700000000",
                    shipping_street=f"{random.randint(1,50)}, Example Road",
                    shipping_city=random.choice(["Dhaka", "Chittagong", "Sylhet", "Rajshahi", "Khulna"]),
                    shipping_district=random.choice(["Dhaka", "Chittagong", "Sylhet", "Rajshahi", "Khulna"]),
                    subtotal=subtotal,
                    shipping_charge=shipping,
                    discount_amount=Decimal("0"),
                    total_amount=total,
                    order_status=status,
                    created_at=timezone.now() - timedelta(days=random.randint(1, 90)),
                )
                for prod, qty in items_data:
                    OrderItem.objects.create(
                        order=order,
                        product=prod,
                        quantity=qty,
                        price_at_purchase=prod.discount_price or prod.price,
                    )
                # Payment
                pm = random.choice(payment_methods)
                pay_status = "completed" if status in ("delivered", "shipped", "processing") else "pending"
                Payment.objects.create(
                    order=order,
                    payment_method=pm,
                    amount=total,
                    payment_status=pay_status,
                )
                orders_created += 1
        self.stdout.write(self.style.SUCCESS(f"  {orders_created} orders ready."))

        # 6. Reviews (only for delivered orders)
        self.stdout.write("Creating reviews...")
        reviews_created = 0
        delivered_orders = Order.objects.filter(order_status="delivered").select_related("user")
        for order in delivered_orders:
            if not order.user:
                continue
            for item in order.items.all():
                # Avoid duplicate reviews
                if Review.objects.filter(user=order.user, product=item.product).exists():
                    continue
                Review.objects.create(
                    user=order.user,
                    product=item.product,
                    rating=random.choice([3, 4, 4, 5, 5]),
                    comment=random.choice(REVIEWS_TEXT),
                    is_verified_purchase=True,
                )
                reviews_created += 1
        self.stdout.write(self.style.SUCCESS(f"  {reviews_created} reviews ready."))

        # 7. Wishlists
        self.stdout.write("Creating wishlists...")
        wl_created = 0
        for user in user_list:
            wishlist_products = random.sample(product_list, random.randint(3, 7))
            for prod in wishlist_products:
                Wishlist.objects.get_or_create(user=user, product=prod)
                wl_created += 1
        self.stdout.write(self.style.SUCCESS(f"  {wl_created} wishlist items ready."))

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("=" * 50))
        self.stdout.write(self.style.SUCCESS("Database seeded successfully!"))
        self.stdout.write(self.style.SUCCESS("=" * 50))
        self.stdout.write(f"  Categories  : {Category.objects.count()}")
        self.stdout.write(f"  Products    : {Product.objects.count()}")
        self.stdout.write(f"  Users       : {User.objects.filter(is_superuser=False).count()}")
        self.stdout.write(f"  Orders      : {Order.objects.count()}")
        self.stdout.write(f"  Reviews     : {Review.objects.count()}")
        self.stdout.write(f"  Wishlists   : {Wishlist.objects.count()}")
        self.stdout.write(f"  Promo Codes : {PromoCode.objects.count()}")
        self.stdout.write("")
        self.stdout.write("  Customer login: fatema@example.com / password123")
