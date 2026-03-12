from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price_at_purchase", "line_total")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "shipping_full_name", "order_status", "total_amount", "created_at")
    list_filter = ("order_status", "created_at")
    search_fields = ("shipping_full_name", "shipping_phone", "guest_email")
    readonly_fields = ("subtotal", "total_amount", "created_at", "updated_at")
    inlines = [OrderItemInline]
    list_editable = ("order_status",)
