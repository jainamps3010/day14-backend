from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Allow React to talk to Flask!

# Database setup
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///nexcred.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


# ============================================
# DATABASE MODELS
# ============================================

class Product(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(200), nullable=False)
    price       = db.Column(db.Float, nullable=False)
    stock       = db.Column(db.Integer, nullable=False)
    category    = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, default="")
    created_at  = db.Column(db.String(50),
                    default=datetime.now().strftime("%d %b %Y"))

    # Convert to dictionary so we can send as JSON
    def to_dict(self):
        return {
            "id":          self.id,
            "name":        self.name,
            "price":       self.price,
            "stock":       self.stock,
            "category":    self.category,
            "description": self.description,
            "created_at":  self.created_at,
        }


class Lead(db.Model):
    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(200), nullable=False)
    company    = db.Column(db.String(200), nullable=False)
    email      = db.Column(db.String(200), nullable=False)
    phone      = db.Column(db.String(20),  default="")
    status     = db.Column(db.String(50),  default="New")
    value      = db.Column(db.Float,       default=0)
    notes      = db.Column(db.Text,        default="")
    created_at = db.Column(db.String(50),
                    default=datetime.now().strftime("%d %b %Y"))

    def to_dict(self):
        return {
            "id":         self.id,
            "name":       self.name,
            "company":    self.company,
            "email":      self.email,
            "phone":      self.phone,
            "status":     self.status,
            "value":      self.value,
            "notes":      self.notes,
            "created_at": self.created_at,
        }


# Create all tables
with app.app_context():
    db.create_all()

    # Add sample data if database is empty
    if Product.query.count() == 0:
        samples = [
            Product(name="Section 29A Due Diligence Report",
                    price=15000, stock=50, category="Legal",
                    description="Automated due diligence for insolvency cases."),
            Product(name="Debt Recovery Dashboard",
                    price=8999, stock=30, category="Finance",
                    description="Track debt recovery cases end to end."),
            Product(name="ESG Compliance Checker",
                    price=12000, stock=8, category="Analytics",
                    description="Automated ESG scoring and compliance reports."),
            Product(name="MCA Director Lookup",
                    price=4999, stock=0, category="Software",
                    description="Search and verify director details from MCA."),
        ]
        db.session.add_all(samples)

    if Lead.query.count() == 0:
        sample_leads = [
            Lead(name="Vikram Nair", company="ABC Insolvency LLP",
                 email="vikram@abclaw.com", phone="9876543210",
                 status="Qualified", value=75000,
                 notes="Interested in Section 29A pipeline"),
            Lead(name="Meera Shah", company="XYZ Capital",
                 email="meera@xyzcap.com", phone="9123456780",
                 status="New", value=50000,
                 notes="Referred by existing client"),
            Lead(name="Rohit Desai", company="Desai & Partners",
                 email="rohit@desailaw.com", phone="9988776655",
                 status="Proposal Sent", value=120000,
                 notes="Wants full ESG advisory package"),
        ]
        db.session.add_all(sample_leads)

    db.session.commit()
    print("✅ Database ready with sample data!")


# ============================================
# PRODUCT API ROUTES
# ============================================

# GET all products
@app.route("/api/products", methods=["GET"])
def get_products():
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products])


# GET single product
@app.route("/api/products/<int:id>", methods=["GET"])
def get_product(id):
    product = Product.query.get_or_404(id)
    return jsonify(product.to_dict())


# POST — Create new product
@app.route("/api/products", methods=["POST"])
def create_product():
    data = request.get_json()  # Get JSON from React

    # Validation
    if not data.get("name") or not data.get("price"):
        return jsonify({"error": "Name and price are required"}), 400

    product = Product(
        name        = data["name"],
        price       = float(data["price"]),
        stock       = int(data.get("stock", 0)),
        category    = data.get("category", "Other"),
        description = data.get("description", ""),
    )

    db.session.add(product)
    db.session.commit()

    return jsonify(product.to_dict()), 201  # 201 = Created


# PUT — Update product
@app.route("/api/products/<int:id>", methods=["PUT"])
def update_product(id):
    product = Product.query.get_or_404(id)
    data = request.get_json()

    product.name        = data.get("name",        product.name)
    product.price       = data.get("price",       product.price)
    product.stock       = data.get("stock",       product.stock)
    product.category    = data.get("category",    product.category)
    product.description = data.get("description", product.description)

    db.session.commit()
    return jsonify(product.to_dict())


# DELETE — Delete product
@app.route("/api/products/<int:id>", methods=["DELETE"])
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": "Product deleted successfully"})


# ============================================
# LEADS API ROUTES
# ============================================

# GET all leads
@app.route("/api/leads", methods=["GET"])
def get_leads():
    leads = Lead.query.all()
    return jsonify([l.to_dict() for l in leads])


# POST — Create lead
@app.route("/api/leads", methods=["POST"])
def create_lead():
    data = request.get_json()

    lead = Lead(
        name    = data["name"],
        company = data["company"],
        email   = data["email"],
        phone   = data.get("phone", ""),
        status  = data.get("status", "New"),
        value   = float(data.get("value", 0)),
        notes   = data.get("notes", ""),
    )

    db.session.add(lead)
    db.session.commit()
    return jsonify(lead.to_dict()), 201


# PUT — Update lead status
@app.route("/api/leads/<int:id>", methods=["PUT"])
def update_lead(id):
    lead = Lead.query.get_or_404(id)
    data = request.get_json()

    lead.name    = data.get("name",    lead.name)
    lead.company = data.get("company", lead.company)
    lead.email   = data.get("email",   lead.email)
    lead.phone   = data.get("phone",   lead.phone)
    lead.status  = data.get("status",  lead.status)
    lead.value   = data.get("value",   lead.value)
    lead.notes   = data.get("notes",   lead.notes)

    db.session.commit()
    return jsonify(lead.to_dict())


# DELETE — Delete lead
@app.route("/api/leads/<int:id>", methods=["DELETE"])
def delete_lead(id):
    lead = Lead.query.get_or_404(id)
    db.session.delete(lead)
    db.session.commit()
    return jsonify({"message": "Lead deleted"})


# ============================================
# DASHBOARD STATS API
# ============================================

@app.route("/api/stats", methods=["GET"])
def get_stats():
    total_products  = Product.query.count()
    total_leads     = Lead.query.count()
    qualified_leads = Lead.query.filter_by(status="Qualified").count()
    total_value     = db.session.query(
                        db.func.sum(Lead.value)).scalar() or 0
    inventory_value = db.session.query(
                        db.func.sum(
                            Product.price * Product.stock
                        )).scalar() or 0

    return jsonify({
        "total_products":  total_products,
        "total_leads":     total_leads,
        "qualified_leads": qualified_leads,
        "pipeline_value":  total_value,
        "inventory_value": inventory_value,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5002)