from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id", "order", "payment_method", "payment_status",
            "transaction_id", "amount", "paid_at",
        ]
        read_only_fields = ["payment_status", "transaction_id", "paid_at"]
