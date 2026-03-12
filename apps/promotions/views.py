from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .models import PromoCode
from .serializers import ValidatePromoSerializer


class ValidatePromoView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ValidatePromoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code = serializer.validated_data["code"]
        order_amount = serializer.validated_data["order_amount"]
        try:
            promo = PromoCode.objects.get(code__iexact=code)
        except PromoCode.DoesNotExist:
            return Response({"detail": "Invalid promo code."}, status=status.HTTP_404_NOT_FOUND)
        valid, message = promo.is_valid(order_amount)
        if not valid:
            return Response({"detail": message}, status=status.HTTP_400_BAD_REQUEST)
        discount = promo.calculate_discount(order_amount)
        return Response({
            "code": promo.code,
            "discount_type": promo.discount_type,
            "discount_value": str(promo.discount_value),
            "discount_amount": str(round(discount, 2)),
            "description": promo.description,
        })
