from rest_framework import serializers
from .models import Category, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "image", "description"]

    def get_image(self, obj):
        return obj.image.url if obj.image else None


class ProductImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ["id", "image", "alt_text", "is_primary", "ordering"]

    def get_image(self, obj):
        return obj.image.url if obj.image else None


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product grid / listing pages."""
    category_name = serializers.CharField(source="category.name", read_only=True)
    category = serializers.PrimaryKeyRelatedField(read_only=True)
    primary_image = serializers.SerializerMethodField()
    secondary_image = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id", "name", "slug", "price", "discount_price",
            "effective_price", "material", "occasion", "is_in_stock",
            "is_featured", "is_new_arrival", "stock_quantity",
            "category", "category_name",
            "primary_image", "secondary_image", "average_rating", "review_count",
        ]

    def _image_url(self, img):
        if not img:
            return None
        return img.image.url if img.image else None

    def get_primary_image(self, obj):
        img = obj.images.filter(is_primary=True).first() or obj.images.first()
        return self._image_url(img)

    def get_secondary_image(self, obj):
        imgs = list(obj.images.all())
        # Second image in ordering (skip the primary)
        non_primary = [i for i in imgs if not i.is_primary]
        return self._image_url(non_primary[0] if non_primary else None)

    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if not reviews:
            return None
        return round(sum(r.rating for r in reviews) / len(reviews), 1)

    def get_review_count(self, obj):
        return obj.reviews.count()


class ProductDetailSerializer(serializers.ModelSerializer):
    """Full serializer for product detail page."""
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id", "name", "slug", "description", "price", "discount_price",
            "effective_price", "stock_quantity", "is_in_stock", "material",
            "occasion", "care_instructions", "is_featured", "is_new_arrival",
            "category", "images", "average_rating", "review_count", "created_at",
        ]

    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if not reviews:
            return None
        return round(sum(r.rating for r in reviews) / len(reviews), 1)

    def get_review_count(self, obj):
        return obj.reviews.count()


class ProductWriteSerializer(serializers.ModelSerializer):
    """For admin create/update operations."""
    class Meta:
        model = Product
        fields = [
            "slug", "name", "category", "description", "price", "discount_price",
            "stock_quantity", "material", "occasion", "care_instructions",
            "is_active", "is_featured", "is_new_arrival",
        ]
        read_only_fields = ["slug"]
