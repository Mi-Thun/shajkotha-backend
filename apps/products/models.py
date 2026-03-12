from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    """
    Top-level product categories (e.g., Earrings, Necklaces, Rings).
    """

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "categories"
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Core product model for jewelry & ornaments.
    """

    class Material(models.TextChoices):
        GOLD_PLATED = "gold_plated", "Gold Plated"
        SILVER = "silver", "Silver"
        OXIDIZED = "oxidized", "Oxidized"
        PEARL = "pearl", "Pearl"
        STONE = "stone", "Stone"
        COPPER = "copper", "Copper"
        OTHER = "other", "Other"

    class Occasion(models.TextChoices):
        CASUAL = "casual", "Casual"
        PARTY = "party", "Party"
        BRIDAL = "bridal", "Bridal"
        FESTIVE = "festive", "Festive"
        OFFICE = "office", "Office"

    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="products")
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    stock_quantity = models.PositiveIntegerField(default=0)
    material = models.CharField(max_length=20, choices=Material.choices, default=Material.OTHER)
    occasion = models.CharField(max_length=20, choices=Occasion.choices, blank=True)
    care_instructions = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)       # for "Trending Now"
    is_new_arrival = models.BooleanField(default=False)    # for "New Arrivals"
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "products"
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def is_in_stock(self):
        return self.stock_quantity > 0

    @property
    def effective_price(self):
        return self.discount_price if self.discount_price else self.price

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    """
    Supports multiple images per product (gallery, hover-zoom, video).
    """

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    ordering = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "product_images"
        ordering = ["ordering"]

    def __str__(self):
        return f"Image for {self.product.name} (primary={self.is_primary})"
