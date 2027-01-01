"""Matriz (arreglo bidimensional) de ventas: meses x grupos de productos."""
from decimal import Decimal

from django.db.models import Sum
from django.db.models.functions import ExtractMonth

from .models import InvoiceDetail, ProductGroup

MONTHS = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]


def sales_matrix(year):
    groups = list(ProductGroup.objects.all())
    column_of = {group.pk: index for index, group in enumerate(groups)}
    # Una lista nueva por fila: [[0] * n] * 12 repetiría la MISMA lista
    matrix = [[Decimal("0.00") for _ in groups] for _ in MONTHS]

    totals = (
        InvoiceDetail.objects.filter(
            invoice__is_active=True,
            invoice__invoice_date__year=year,
        )
        .annotate(month=ExtractMonth("invoice__invoice_date"))
        .values("month", "product__group")
        .annotate(amount=Sum("subtotal"))
    )
    for row in totals:
        matrix[row["month"] - 1][column_of[row["product__group"]]] = row["amount"]

    return {
        "groups": groups,
        "rows": [(name, values, sum(values)) for name, values in zip(MONTHS, matrix, strict=True)],
        "column_totals": [sum(column) for column in zip(*matrix, strict=True)],
        "grand_total": sum(map(sum, matrix)),
    }


def top_products(year, limit=5):
    """Los productos más vendidos del año, por unidades."""
    return list(
        InvoiceDetail.objects.filter(invoice__is_active=True, invoice__invoice_date__year=year)
        .values("product__name")
        .annotate(units=Sum("quantity"), amount=Sum("subtotal"))
        .order_by("-units", "product__name")[:limit]
    )
