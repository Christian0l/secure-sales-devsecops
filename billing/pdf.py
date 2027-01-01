"""Factura en PDF. Es un documento interno: NO es un comprobante electrónico del SRI."""
from html import escape
from io import BytesIO

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def invoice_pdf(invoice):
    buffer = BytesIO()
    styles = getSampleStyleSheet()
    customer = invoice.customer
    date = timezone.localtime(invoice.invoice_date)
    title = f"Factura #{invoice.pk}"
    if not invoice.is_active:
        title += " (ANULADA)"

    rows = [["Producto", "Cant.", "P. unit.", "Desc. %", "IVA %", "Subtotal"]]
    for detail in invoice.details.select_related("product"):
        rows.append([
            # Paragraph interpreta etiquetas: hay que escapar lo escrito por usuarios
            Paragraph(escape(detail.product.name), styles["Normal"]),
            detail.quantity,
            f"${detail.unit_price}",
            f"{detail.discount}",
            f"{detail.tax_rate}",
            f"${detail.subtotal}",
        ])
    rows += [
        ["", "", "", "", "Subtotal", f"${invoice.subtotal}"],
        ["", "", "", "", "IVA", f"${invoice.tax}"],
        ["", "", "", "", "TOTAL", f"${invoice.total}"],
    ]
    table = Table(rows, colWidths=[170, 45, 65, 55, 50, 70], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -4), 0.5, colors.grey),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("FONTNAME", (4, -1), (-1, -1), "Helvetica-Bold"),
    ]))

    SimpleDocTemplate(buffer, title=title).build([
        Paragraph(title, styles["Title"]),
        Paragraph(f"Cliente: {escape(customer.full_name)}", styles["Normal"]),
        Paragraph(f"Cédula / RUC: {escape(customer.dni)}", styles["Normal"]),
        Paragraph(f"Fecha: {date:%d/%m/%Y %H:%M}", styles["Normal"]),
        Spacer(1, 16),
        table,
        Spacer(1, 16),
        Paragraph("Documento sin validez tributaria.", styles["Italic"]),
    ])
    return buffer.getvalue()
