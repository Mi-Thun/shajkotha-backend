from django.db import models


class Payment(models.Model):
    """
    Payment record linked one-to-one to an Order.
    Supports local Bangladeshi payment gateways (bKash, Nagad, SSLCommerz) and COD.
    """

    class Method(models.TextChoices):
        CARD = "card", "Card (Visa/Mastercard)"
        BKASH = "bkash", "bKash"
        NAGAD = "nagad", "Nagad"
        ROCKET = "rocket", "Rocket"
        SSLCOMMERZ = "sslcommerz", "SSLCommerz"
        CASH_ON_DELIVERY = "cod", "Cash on Delivery"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    order = models.OneToOneField(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="payment",
    )
    payment_method = models.CharField(max_length=20, choices=Method.choices)
    payment_status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    transaction_id = models.CharField(max_length=255, blank=True)
    gateway_response = models.JSONField(blank=True, null=True)  # raw gateway response for debugging
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "payments"
        verbose_name = "Payment"
        verbose_name_plural = "Payments"

    def __str__(self):
        return f"Payment #{self.pk} — {self.payment_method} ({self.payment_status})"
