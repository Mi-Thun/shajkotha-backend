import django_filters
from .models import Product


class ProductFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    material = django_filters.MultipleChoiceFilter(choices=Product.Material.choices)
    occasion = django_filters.MultipleChoiceFilter(choices=Product.Occasion.choices)
    category = django_filters.CharFilter(field_name="category__slug")
    in_stock = django_filters.BooleanFilter(method="filter_in_stock")
    is_featured = django_filters.BooleanFilter()
    is_new_arrival = django_filters.BooleanFilter()

    class Meta:
        model = Product
        fields = ["material", "occasion", "category", "is_featured", "is_new_arrival"]

    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(stock_quantity__gt=0)
        return queryset.filter(stock_quantity=0)
