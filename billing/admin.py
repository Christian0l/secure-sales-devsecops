from django.contrib import admin

from .models import (
    Brand,
    Customer,
    CustomerProfile,
    ElectronicDocument,
    Invoice,
    InvoiceDetail,
    Product,
    ProductGroup,
    Supplier,
)


@admin.register(Brand, ProductGroup, Supplier)
class NamedAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active"]
    search_fields = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "brand", "group", "unit_price", "tax_rate", "stock"]
    list_filter = ["brand", "group", "is_active"]
    search_fields = ["name"]
    filter_horizontal = ["suppliers"]


class ProfileInline(admin.StackedInline):
    model = CustomerProfile
    can_delete = False


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["dni", "last_name", "first_name", "is_active"]
    search_fields = ["dni", "last_name", "first_name"]
    inlines = [ProfileInline]


class DetailInline(admin.TabularInline):
    model = InvoiceDetail
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    """Solo lectura: las facturas se crean y anulan desde el sistema."""

    list_display = ["id", "customer", "invoice_date", "total", "is_active"]
    inlines = [DetailInline]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ElectronicDocument)
class ElectronicDocumentAdmin(admin.ModelAdmin):
    list_display = ["invoice", "sequential", "status"]
    list_filter = ["status"]
    exclude = ["signed_xml"]
