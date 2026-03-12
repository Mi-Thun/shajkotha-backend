from rest_framework import serializers
from .models import Order, OrderItem
from apps.products.serializers import ProductListSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        source="product", queryset=__import__("apps.products.models", fromlist=["Product"]).Product.objects.all(),
        write_only=True,
    )
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_id", "quantity", "price_at_purchase", "line_total"]
        read_only_fields = ["price_at_purchase"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = [
            "id", "order_status", "shipping_full_name", "shipping_phone",
            "shipping_street", "shipping_city", "shipping_district",
            "shipping_postal_code", "guest_email",
            "subtotal", "shipping_charge", "discount_amount", "total_amount",
            "notes", "items", "created_at",
        ]
        read_only_fields = [
            "order_status", "subtotal", "discount_amount", "total_amount", "created_at",
        ]

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        order = Order.objects.create(**validated_data)
        subtotal = 0
        for item_data in items_data:
            product = item_data["product"]
            qty = item_data["quantity"]
            price = product.effective_price
            OrderItem.objects.create(
                order=order, product=product, quantity=qty, price_at_purchase=price
            )
            subtotal += price * qty
            # Decrement stock
            product.stock_quantity = max(0, product.stock_quantity - qty)
            product.save(update_fields=["stock_quantity"])

        order.subtotal = subtotal
        order.total_amount = subtotal + order.shipping_charge - order.discount_amount
        order.save(update_fields=["subtotal", "total_amount"])
        return order


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ["order_status"]
