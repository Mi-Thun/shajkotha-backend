from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.utils import timezone
from .models import Payment
from .serializers import PaymentSerializer
from apps.orders.models import Order


class InitiatePaymentView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        order_id = request.data.get("order_id")
        method = request.data.get("payment_method")
        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
        if hasattr(order, "payment"):
            return Response({"detail": "Payment already exists."}, status=status.HTTP_400_BAD_REQUEST)
        payment = Payment.objects.create(order=order, payment_method=method, amount=order.total_amount)
        if method == Payment.Method.CASH_ON_DELIVERY:
            payment.payment_status = Payment.Status.PENDING
            payment.save()
            order.order_status = Order.Status.CONFIRMED
            order.save(update_fields=["order_status"])
            return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
        return Response(
            {"payment_id": payment.id, "gateway": method,
             "redirect_url": f"/api/payments/verify/?payment_id={payment.id}"},
            status=status.HTTP_201_CREATED,
        )


class VerifyPaymentView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        payment_id = request.data.get("payment_id")
        transaction_id = request.data.get("transaction_id", "")
        try:
            payment = Payment.objects.select_related("order").get(pk=payment_id)
        except Payment.DoesNotExist:
            return Response({"detail": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)
        payment.payment_status = Payment.Status.COMPLETED
        payment.transaction_id = transaction_id
        payment.paid_at = timezone.now()
        payment.save()
        payment.order.order_status = Order.Status.CONFIRMED
        payment.order.save(update_fields=["order_status"])
        return Response(PaymentSerializer(payment).data)


class SSLCommerzWebhookView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        tran_id = data.get("tran_id", "")
        status_str = data.get("status", "")
        if status_str == "VALID":
            try:
                payment = Payment.objects.select_related("order").get(transaction_id=tran_id)
                payment.payment_status = Payment.Status.COMPLETED
                payment.gateway_response = data
                payment.paid_at = timezone.now()
                payment.save()
                payment.order.order_status = Order.Status.CONFIRMED
                payment.order.save(update_fields=["order_status"])
            except Payment.DoesNotExist:
                pass
        return Response({"status": "received"})
