from django.contrib import admin
from .models import Category, Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ("image", "alt_text", "is_primary", "ordering")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "discount_price", "stock_quantity", "material", "is_active", "is_featured")
    list_filter = ("category", "material", "occasion", "is_active", "is_featured", "is_new_arrival")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    list_editable = ("stock_quantity", "is_active", "is_featured")
    inlines = [ProductImageInline]
    fieldsets = (
        ("Basic Info", {"fields": ("name", "slug", "category", "description", "care_instructions")}),
        ("Pricing & Stock", {"fields": ("price", "discount_price", "stock_quantity")}),
        ("Attributes", {"fields": ("material", "occasion")}),
        ("Visibility", {"fields": ("is_active", "is_featured", "is_new_arrival")}),
    )
