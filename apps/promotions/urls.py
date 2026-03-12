from django.urls import path
from . import views

urlpatterns = [
    path("validate/", views.ValidatePromoView.as_view(), name="validate_promo"),
]
