from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from shared.models import NamedModel, TimeStampedModel
from shared.validators import validate_cedula_ec

POSITIVE = [MinValueValidator(Decimal("0.01"))]


class Brand(NamedModel):
    description = models.TextField("descripción", blank=True)

    class Meta(NamedModel.Meta):
        verbose_name = "marca"


class ProductGroup(NamedModel):
    class Meta(NamedModel.Meta):
        verbose_name = "grupo"


class Supplier(NamedModel):
    contact_name = models.CharField("contacto", max_length=200, blank=True)
    email = models.EmailField("correo", blank=True)
    phone = models.CharField("teléfono", max_length=20, blank=True)
    address = models.TextField("dirección", blank=True)

    class Meta(NamedModel.Meta):
        verbose_name = "proveedor"
        verbose_name_plural = "proveedores"


class Product(TimeStampedModel):
    TAX_RATES = [
        (Decimal("15.00"), "15 %"),
        (Decimal("5.00"), "5 %"),
        (Decimal("0.00"), "0 %"),
    ]
    LOW_STOCK = 5

    name = models.CharField("nombre", max_length=200)
    description = models.TextField("descripción", blank=True)
    brand = models.ForeignKey(
        Brand,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="marca",
    )
    group = models.ForeignKey(
        ProductGroup,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="grupo",
    )
    suppliers = models.ManyToManyField(
        Supplier,
        related_name="products",
        blank=True,
        verbose_name="proveedores",
    )
    unit_price = models.DecimalField(
        "precio",
        max_digits=12,
        decimal_places=2,
        validators=POSITIVE,
    )
    tax_rate = models.DecimalField(
        "IVA",
        max_digits=4,
        decimal_places=2,
        choices=TAX_RATES,
        default=Decimal("15.00"),
    )
    stock = models.PositiveIntegerField("stock", default=0)

    class Meta:
        ordering = ["name"]
        verbose_name = "producto"

    def __str__(self):
        return f"{self.name} ({self.brand})"

    @property
    def stock_status(self):
        if self.stock == 0:
            return "Agotado"
        if self.stock <= self.LOW_STOCK:
            return "Bajo"
        return "Disponible"


class Customer(TimeStampedModel):
    dni = models.CharField(
        "cédula / RUC",
        max_length=13,
        unique=True,
        validators=[validate_cedula_ec],
    )
    first_name = models.CharField("nombres", max_length=100)
    last_name = models.CharField("apellidos", max_length=100)
    email = models.EmailField("correo", blank=True)
    phone = models.CharField("teléfono", max_length=20, blank=True)
    address = models.TextField("dirección", blank=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = "cliente"

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class CustomerProfile(models.Model):
    TAXPAYER = [("final", "Consumidor final"), ("ruc", "RUC"), ("rimpe", "RIMPE")]
    PAYMENT = [
        ("cash", "Contado"),
        ("credit_15", "15 días"),
        ("credit_30", "30 días"),
        ("credit_60", "60 días"),
    ]

    customer = models.OneToOneField(
        Customer,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    taxpayer_type = models.CharField(max_length=10, choices=TAXPAYER, default="final")
    payment_terms = models.CharField(max_length=15, choices=PAYMENT, default="cash")
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Perfil de {self.customer}"


class Invoice(models.Model):
    DELIVERY = [("pending", "Pendiente"), ("delivered", "Entregada")]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="invoices",
        verbose_name="cliente",
    )
    invoice_date = models.DateTimeField("fecha", auto_now_add=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax = models.DecimalField("IVA", max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    delivery_status = models.CharField(
        "entrega",
        max_length=10,
        choices=DELIVERY,
        default="pending",
    )
    is_active = models.BooleanField("vigente", default=True)

    class Meta:
        ordering = ["-invoice_date", "-id"]
        verbose_name = "factura"

    def __str__(self):
        return f"Factura #{self.pk} - {self.customer}"


class InvoiceDetail(models.Model):
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="details",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="invoice_details",
    )
    quantity = models.PositiveIntegerField("cantidad")
    # Copias del momento de la venta: si luego cambia el producto, la factura no
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    tax_rate = models.DecimalField(max_digits=4, decimal_places=2)
    discount = models.DecimalField("descuento %", max_digits=5, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"


class SriSequence(models.Model):
    """Último secuencial usado por establecimiento, punto de emisión y ambiente."""

    establishment = models.CharField(max_length=3)
    point = models.CharField(max_length=3)
    environment = models.CharField(max_length=1)
    last = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["establishment", "point", "environment"],
                name="unique_sri_sequence",
            )
        ]

    def __str__(self):
        return f"{self.establishment}-{self.point}: {self.last}"


class ElectronicDocument(models.Model):
    """Comprobante electrónico de una factura."""

    STATUS = [
        ("signed", "Firmado, sin enviar"),
        ("received", "Recibido, en proceso"),
        ("authorized", "Autorizado"),
        ("rejected", "Rechazado"),
    ]

    invoice = models.OneToOneField(Invoice, on_delete=models.PROTECT, related_name="electronic")
    sequential = models.PositiveIntegerField()
    access_key = models.CharField(max_length=49, unique=True)
    status = models.CharField(max_length=10, choices=STATUS, default="signed")
    signed_xml = models.TextField()
    messages = models.TextField(blank=True)

    def __str__(self):
        return self.access_key
