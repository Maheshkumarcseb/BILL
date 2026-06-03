from extensions import db

class Invoice(db.Model):
    __tablename__ = "invoice"
    id = db.Column(db.Integer, primary_key=True)
    invoice_no = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)

    # Buyer fields (new)
    buyer_name = db.Column(db.String(300), nullable=False)
    buyer_address = db.Column(db.Text, nullable=True)
    buyer_gstin = db.Column(db.String(50), nullable=True)
    buyer_state = db.Column(db.String(100), nullable=True)

    description = db.Column(db.String(500), nullable=False)
    hsn = db.Column(db.String(50), nullable=True)
    amount = db.Column(db.Numeric(12,2), nullable=False)
    cgst = db.Column(db.Numeric(12,2), nullable=False)
    sgst = db.Column(db.Numeric(12,2), nullable=False)
    total = db.Column(db.Numeric(12,2), nullable=False)
