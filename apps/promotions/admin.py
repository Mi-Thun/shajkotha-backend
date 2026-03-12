from django.contrib import admin
from .models import PromoCode


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_type", "discount_value", "used_count", "is_active", "valid_until")
    list_filter = ("discount_type", "is_active")
    search_fields = ("code", "description")
    list_editable = ("is_active",)
