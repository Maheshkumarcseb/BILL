from flask import Blueprint, render_template, request, redirect, url_for, send_file, current_app
from extensions import db
from database.models import Invoice
from services.invoice_service import build_invoice_pdf
import datetime
import os

invoice_bp = Blueprint("invoice", __name__, template_folder="../templates")

@invoice_bp.route("/new", methods=["GET", "POST"])
def new_invoice():
    if request.method == "POST":
        date = datetime.datetime.strptime(request.form["date"], "%Y-%m-%d").date()
        amount = float(request.form["amount"] or 0)
        cgst = float(request.form["cgst"] or 0)
        sgst = float(request.form["sgst"] or 0)
        total = float(request.form["total"] or (amount + cgst + sgst))

        invoice = Invoice(
            invoice_no=request.form["invoice_no"],
            date=date,
            buyer_name=request.form.get("buyer_name"),
            buyer_address=request.form.get("buyer_address"),
            buyer_gstin=request.form.get("buyer_gstin"),
            buyer_state=request.form.get("buyer_state"),
            description=request.form["description"],
            hsn=request.form.get("hsn", "998399"),
            amount=amount,
            cgst=cgst,
            sgst=sgst,
            total=total
        )
        db.session.add(invoice)
        db.session.commit()
        return redirect(url_for("invoice.view_invoice", invoice_id=invoice.id))
    return render_template("invoice_form.html")


@invoice_bp.route("/view/<int:invoice_id>")
def view_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    return render_template("invoice_view.html", invoice=invoice)

@invoice_bp.route("/download/<int:invoice_id>")
def download_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    folder, filename = build_invoice_pdf(invoice)  # returns (folder, filepath)
    return send_file(filename, as_attachment=True, download_name=os.path.basename(filename))
