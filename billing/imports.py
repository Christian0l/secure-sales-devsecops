"""Carga de productos desde un archivo CSV."""
import csv
import io

from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Brand, Product, ProductGroup

COLUMNS = ["name", "brand", "group", "unit_price", "tax_rate", "stock"]


def get_or_create_named(model, name):
    """Busca por nombre; si no existe, valida antes de crear (largo, vacío)."""
    item = model.objects.filter(name=name).first()
    if item is None:
        item = model(name=name)
        item.full_clean()
        item.save()
    return item


def import_products(file):
    """Devuelve (creados, errores). Si hay un error no se guarda nada."""
    try:
        text = file.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        return 0, ["El archivo debe estar en formato CSV UTF-8."]

    try:
        # Se lee todo aquí: el módulo csv falla si un campo es demasiado largo
        reader = csv.DictReader(io.StringIO(text))
        columns, rows = reader.fieldnames, list(reader)
    except csv.Error:
        return 0, ["El archivo CSV está dañado o tiene un campo demasiado largo."]
    if columns != COLUMNS:
        return 0, [f"La primera línea debe ser: {','.join(COLUMNS)}"]

    created, errors = 0, []
    with transaction.atomic():
        for number, row in enumerate(rows, start=2):
            try:
                product = Product(
                    name=(row["name"] or "").strip(),
                    brand=get_or_create_named(Brand, row["brand"].strip()),
                    group=get_or_create_named(ProductGroup, row["group"].strip()),
                    unit_price=row["unit_price"],
                    tax_rate=row["tax_rate"],
                    stock=row["stock"],
                )
                product.full_clean()
                product.save()
                created += 1
            except (ValidationError, ValueError, AttributeError) as error:
                messages = getattr(error, "messages", ["fila incompleta o inválida"])
                errors.append(f"Línea {number}: {' '.join(messages)}")
        if errors:
            transaction.set_rollback(True)
            created = 0
    return created, errors
