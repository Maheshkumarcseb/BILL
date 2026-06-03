# services/invoice_service.py
import os
from datetime import datetime
from decimal import Decimal
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Frame, KeepInFrame
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from num2words import num2words

def rupee(x):
    return f"₹ {float(x):,.2f}"

def amount_in_words(amount):
    n = int(round(float(amount)))
    # en_IN gives Indian grouping and words
    words = num2words(n, to='cardinal', lang='en_IN')
    words = words.replace(" and", "")
    return f"INR {words.title()} Only"

def build_invoice_pdf(invoice):
    """
    invoice: SQLAlchemy object with fields:
      invoice_no, date (date), buyer, description, hsn, amount, cgst, sgst, total
    Returns: (folder, filename) where filename is the full path to the generated PDF.
    """
    folder = "generated_invoices"
    os.makedirs(folder, exist_ok=True)
    filename = os.path.join(folder, f"{invoice.invoice_no}.pdf")

    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=12*mm, leftMargin=12*mm,
        topMargin=12*mm, bottomMargin=12*mm
    )

    styles = getSampleStyleSheet()
    normal = styles['Normal']
    normal.fontName = 'Helvetica'
    small = ParagraphStyle('small', parent=normal, fontSize=9, leading=11)
    bold = ParagraphStyle('bold', parent=normal, fontName='Helvetica-Bold', fontSize=10)
    title = ParagraphStyle('title', parent=normal, fontName='Helvetica-Bold', fontSize=14, alignment=1)
    italic = ParagraphStyle('italic', parent=normal, fontName='Helvetica-Oblique', fontSize=9)

    elements = []

    # Header block (centered title + seller details left)
    elements.append(Paragraph("Tax Invoice", title))
    elements.append(Spacer(1, 6))

    # Seller details (left) and invoice meta (right) as a 2-column table
    seller = [
        Paragraph("<b>Maa Shakambhari Traders</b>", bold),
        Paragraph("Pupri, Sitamarhi", small),
        Paragraph("GSTIN/UIN: 10ADIPN1378D1ZY", small),
        Paragraph("State Name : Bihar, Code : 10", small)
    ]
    meta = [
        Paragraph(f"<b>Invoice No.</b> {invoice.invoice_no}", small),
        Paragraph(f"<b>Dated</b> {invoice.date.strftime('%d-%b-%y')}", small),
        Spacer(1,2),
        Paragraph("Delivery Note", small),
        Paragraph("Mode/Terms of Payment", small)
    ]
    header_table = Table([[seller, meta]], colWidths=[320, 160])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 8))

    # Buyer block
    elements.append(Paragraph("<b>Buyer (Bill to)</b>", bold))
    elements.append(Paragraph(invoice.buyer_name, small))
    if invoice.buyer_address:
        # keep line breaks in address
        for line in str(invoice.buyer_address).splitlines():
            elements.append(Paragraph(line, small))
    if invoice.buyer_gstin:
        elements.append(Paragraph(f"GSTIN/UIN: {invoice.buyer_gstin}", small))
    if invoice.buyer_state:
        elements.append(Paragraph(f"State Name : {invoice.buyer_state}", small))
    elements.append(Spacer(1, 8))


    # Terms of Delivery table (6 rows as in original)
    terms_data = [
        ["Invoice No. " + invoice.invoice_no, "Dated " + invoice.date.strftime('%d-%b-%y')],
        ["Delivery Note", "Mode/Terms of Payment"],
        ["Reference No. & Date.", "Other References"],
        ["Buyer's Order No.", "Dated"],
        ["Dispatch Doc No.", "Delivery Note Date"],
        ["Dispatched through", "Destination"]
    ]
    terms_table = Table(terms_data, colWidths=[240, 240])
    terms_table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.4, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.whitesmoke),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(terms_table)
    elements.append(Spacer(1, 8))

    # Services table (exact columns and rows)
    services_header = ["Sl No.", "Description of Services", "HSN/SAC", "Quantity", "Rate (Incl. of Tax)", "Rate", "per", "Amount"]
    services_rows = [
        ["1", invoice.description, invoice.hsn or "998399", "", "", "", "", f"{float(invoice.amount):,.2f}"],
        ["", "Cgst", "", "", "", "", "", f"{float(invoice.cgst):,.2f}"],
        ["", "Sgst", "", "", "", "", "", f"{float(invoice.sgst):,.2f}"],
        ["", "", "", "", "", "", "", ""],
        ["", "Total", "", "", "", "", "", rupee(invoice.total)]
    ]
    services_table = Table([services_header] + services_rows, colWidths=[30, 170, 60, 50, 80, 50, 30, 80])
    services_table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.45, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('ALIGN', (-1,1), (-1,-1), 'RIGHT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(services_table)
    elements.append(Spacer(1, 8))

    # Amount in words (exact label)
    elements.append(Paragraph("<b>Amount Chargeable (in words)</b>", bold))
    elements.append(Paragraph(amount_in_words(invoice.total), small))
    elements.append(Spacer(1, 6))

    # E. & O.E line
    elements.append(Paragraph("E. & O.E", small))
    elements.append(Spacer(1, 8))

    # Tax summary table (two-row header like original)
    tax_header = [
        ["", "Taxable Value", "Central Tax", "", "State Tax", "", "Total Tax Amount"],
        ["", "", "Rate", "Amount", "Rate", "Amount", ""]
    ]
    tax_values = [
        ["", f"{float(invoice.amount):,.2f}", "9%", f"{float(invoice.cgst):,.2f}", "9%", f"{float(invoice.sgst):,.2f}", f"{float(invoice.cgst)+float(invoice.sgst):,.2f}"],
        ["Total:", f"{float(invoice.amount):,.2f}", "", f"{float(invoice.cgst):,.2f}", "", f"{float(invoice.sgst):,.2f}", f"{float(invoice.cgst)+float(invoice.sgst):,.2f}"]
    ]
    # Build combined table rows
    tax_table_rows = tax_header + tax_values
    tax_table = Table(tax_table_rows, colWidths=[40, 90, 60, 70, 60, 70, 80])
    tax_table.setStyle(TableStyle([
        ('SPAN', (0,0), (0,1)),
        ('GRID', (0,0), (-1,-1), 0.45, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(tax_table)
    elements.append(Spacer(1, 8))

    # Tax amount in words
    total_tax = float(invoice.cgst) + float(invoice.sgst)
    elements.append(Paragraph(f"Tax Amount (in words) : {amount_in_words(total_tax)}", small))
    elements.append(Spacer(1, 8))

    # Declaration and signature area
    elements.append(Paragraph("<b>Declaration</b>", bold))
    elements.append(Paragraph("We declare that this invoice shows the actual price of the goods described and that all particulars are true and correct.", small))
    elements.append(Spacer(1, 18))
    elements.append(Paragraph("for Maa Shakambhari Traders", small))
    elements.append(Spacer(1, 18))
    elements.append(Paragraph("Authorised Signatory", small))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("This is a Computer Generated Invoice", italic))

    # Build PDF
    doc.build(elements)
    return folder, filename
