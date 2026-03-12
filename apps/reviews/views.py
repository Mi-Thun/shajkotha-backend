from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from .models import Review
from .serializers import ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        qs = Review.objects.select_related("user", "product")
        product_id = self.request.query_params.get("product")
        if product_id:
            qs = qs.filter(product_id=product_id)
        return qs

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        product_id = self.request.data.get("product")
        from apps.orders.models import Order
        verified = Order.objects.filter(
            user=self.request.user,
            items__product_id=product_id,
            order_status="delivered",
        ).exists()
        serializer.save(user=self.request.user, is_verified_purchase=verified)

    def get_object(self):
        obj = super().get_object()
        if self.action in ("update", "partial_update", "destroy"):
            if obj.user != self.request.user and not self.request.user.is_staff:
                raise PermissionDenied("You can only modify your own reviews.")
        return obj
