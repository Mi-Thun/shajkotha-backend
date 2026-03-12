from django.urls import path
from . import views

urlpatterns = [
    path("initiate/", views.InitiatePaymentView.as_view(), name="initiate_payment"),
    path("verify/", views.VerifyPaymentView.as_view(), name="verify_payment"),
    path("webhook/sslcommerz/", views.SSLCommerzWebhookView.as_view(), name="sslcommerz_webhook"),
]
