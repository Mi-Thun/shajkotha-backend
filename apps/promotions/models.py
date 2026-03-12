from django.db import models
from django.utils import timezone


class PromoCode(models.Model):
    """
    Discount / promo codes for checkout.
    Supports both percentage-based and fixed-amount discounts.
    """

    class DiscountType(models.TextChoices):
        PERCENTAGE = "percentage", "Percentage (%)"
        FIXED = "fixed", "Fixed Amount (৳)"

    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    discount_type = models.CharField(max_length=10, choices=DiscountType.choices)
    discount_value = models.DecimalField(max_digits=8, decimal_places=2)
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_uses = models.PositiveIntegerField(null=True, blank=True)  # None = unlimited
    used_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "promo_codes"
        verbose_name = "Promo Code"
        verbose_name_plural = "Promo Codes"

    def is_valid(self, order_amount):
        now = timezone.now()
        if not self.is_active:
            return False, "This promo code is inactive."
        if self.valid_until and now > self.valid_until:
            return False, "This promo code has expired."
        if self.max_uses and self.used_count >= self.max_uses:
            return False, "This promo code has reached its usage limit."
        if order_amount < self.min_order_amount:
            return False, f"Minimum order amount is ৳{self.min_order_amount}."
        return True, "Valid"

    def calculate_discount(self, order_amount):
        if self.discount_type == self.DiscountType.PERCENTAGE:
            return (self.discount_value / 100) * order_amount
        return self.discount_value

    def __str__(self):
        return f"{self.code} ({self.discount_type}: {self.discount_value})"
