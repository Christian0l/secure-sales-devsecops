"""Reglas de negocio. Las vistas solo llaman a estas funciones."""
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction

from shared.calculations import invoice_totals, line_subtotal

from .models import Invoice, InvoiceDetail, Product


def _merge_lines(items):
    """Valida las líneas y suma las que repiten producto."""
    merged = {}
    for product, quantity, *rest in items:
        discount = (rest[0] if rest else None) or Decimal("0")
        if quantity < 1:
            raise ValidationError("La cantidad debe ser mayor que cero.")
        if not 0 <= discount <= settings.MAX_DISCOUNT:
            raise ValidationError(f"El descuento máximo es {settings.MAX_DISCOUNT} %.")
        previous = merged.get(product.pk)
        if previous and previous[1] != discount:
            raise ValidationError(f"{product.name} está repetido con descuentos distintos.")
        merged[product.pk] = (quantity + (previous[0] if previous else 0), discount)
    if not merged:
        raise ValidationError("Agregue al menos un producto.")
    return merged


@transaction.atomic
def create_invoice(customer, items):
    """
    items: lista de tuplas (producto, cantidad) o (producto, cantidad, descuento).
    Todo o nada: si falla una línea no queda factura ni se mueve el stock.
    """
    merged = _merge_lines(items)

    # select_for_update bloquea las filas para que dos cajas no vendan lo mismo
    products = Product.objects.select_for_update().in_bulk(merged)
    invoice = Invoice.objects.create(customer=customer)
    lines = []
    for pk, (quantity, discount) in merged.items():
        product = products[pk]
        if quantity > product.stock:
            raise ValidationError(
                f"Stock insuficiente de {product.name}: hay {product.stock}."
            )
        subtotal = line_subtotal(quantity, product.unit_price, discount)
        InvoiceDetail.objects.create(
            invoice=invoice,
            product=product,
            quantity=quantity,
            unit_price=product.unit_price,
            tax_rate=product.tax_rate,
            discount=discount,
            subtotal=subtotal,
        )
        product.stock -= quantity
        product.save(update_fields=["stock", "updated_at"])
        lines.append((subtotal, product.tax_rate))

    invoice.subtotal, invoice.tax, invoice.total = invoice_totals(lines)
    invoice.save()
    return invoice


@transaction.atomic
def annul_invoice(invoice_id):
    """Una factura no se borra: se anula y se devuelve el stock."""
    invoice = Invoice.objects.select_for_update().get(pk=invoice_id)
    if not invoice.is_active:
        raise ValidationError("La factura ya está anulada.")
    for detail in invoice.details.select_related("product"):
        product = Product.objects.select_for_update().get(pk=detail.product_id)
        product.stock += detail.quantity
        product.save(update_fields=["stock", "updated_at"])
    invoice.is_active = False
    invoice.save(update_fields=["is_active"])
    return invoice


@transaction.atomic
def deliver_next():
    """Cola FIFO: atiende la factura pendiente más antigua."""
    invoice = (
        Invoice.objects.select_for_update()
        .filter(is_active=True, delivery_status="pending")
        .order_by("invoice_date", "id")
        .first()
    )
    if invoice:
        invoice.delivery_status = "delivered"
        invoice.save(update_fields=["delivery_status"])
    return invoice
