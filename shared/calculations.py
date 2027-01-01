"""Funciones puras de cálculo. El dinero SIEMPRE es Decimal, nunca float."""
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def money(value):
    """Redondea a dos decimales."""
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def line_subtotal(quantity, unit_price, discount=Decimal("0")):
    """discount es un porcentaje de 0 a 100."""
    gross = money(quantity * unit_price)
    return gross - money(gross * discount / 100)


def invoice_totals(lines):
    """
    lines: lista de tuplas (subtotal, porcentaje_iva).
    Devuelve (subtotal, iva, total). El IVA se redondea por cada tarifa.
    """
    bases = {}
    for subtotal, rate in lines:
        bases[rate] = bases.get(rate, Decimal("0")) + subtotal
    subtotal = money(sum(bases.values(), Decimal("0")))
    tax = sum(
        (money(base * rate / 100) for rate, base in bases.items()),
        Decimal("0.00"),
    )
    return subtotal, tax, subtotal + tax
