"""
Admin configuration for products app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import ProductCategory, Product, ProductImage


class ProductImageInline(admin.TabularInline):
    """Inline admin for ProductImage."""

    model = ProductImage
    extra = 1
    fields = ('image', 'caption', 'order')
    ordering = ('order', 'created_at')


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    """Admin interface for ProductCategory."""

    list_display = ('name', 'slug', 'icon', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('order', 'is_active')
    ordering = ('order', 'name')
    readonly_fields = ('created_at', 'updated_at')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin interface for Product."""

    list_display = ('name', 'slug', 'category', 'status', 'is_featured', 'is_active', 'order', 'created_at')
    list_filter = ('category', 'status', 'is_featured', 'is_active', 'created_at')
    search_fields = ('name', 'slug', 'short_description', 'description', 'features')
    list_editable = ('status', 'is_featured', 'is_active', 'order')
    ordering = ('-is_featured', 'order', 'name')
    readonly_fields = ('created_at', 'updated_at')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'category', 'short_description', 'description')
        }),
        (_('Media'), {
            'fields': ('image', 'gallery_images')
        }),
        (_('Details'), {
            'fields': ('features', 'pricing', 'website_url', 'documentation_url', 'status')
        }),
        (_('Display'), {
            'fields': ('is_featured', 'is_active', 'order')
        }),
        (_('SEO'), {
            'fields': ('meta_title', 'meta_description', 'og_image'),
            'classes': ('collapse',),
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """Admin interface for ProductImage."""

    list_display = ('product', 'caption', 'order', 'created_at')
    list_filter = ('product', 'created_at')
    search_fields = ('product__name', 'caption')
    list_editable = ('order',)
    ordering = ('product', 'order', 'created_at')
    readonly_fields = ('created_at', 'updated_at')