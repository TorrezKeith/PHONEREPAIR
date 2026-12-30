from datetime import datetime
from extensions import db

REPAIR_STATUSES = [
    "booked",
    "phone_received",
    "in_repair",
    "ready",
    "collected",
]


class Brand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    models = db.relationship("PhoneModel", backref="brand", lazy=True)

    def to_dict(self, with_models=False):
        data = {"id": self.id, "name": self.name}
        if with_models:
            data["models"] = [m.to_dict() for m in self.models]
        return data


class PhoneModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    brand_id = db.Column(db.Integer, db.ForeignKey("brand.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "brand_id": self.brand_id,
            "brand": self.brand.name,
        }


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="")
    price = db.Column(db.Integer, nullable=False)          # KES
    stock = db.Column(db.Integer, nullable=False, default=0)
    quality = db.Column(db.String(40), default="Original")
    image_url = db.Column(db.String(300), default="")
    # 0 means fitting is not offered for this product
    fitting_price = db.Column(db.Integer, nullable=False, default=0)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"))
    phone_model_id = db.Column(db.Integer, db.ForeignKey("phone_model.id"))

    category = db.relationship("Category")
    phone_model = db.relationship("PhoneModel")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "stock": self.stock,
            "in_stock": self.stock > 0,
            "quality": self.quality,
            "image_url": self.image_url,
            "fitting_price": self.fitting_price,
            "offers_fitting": self.fitting_price > 0,
            "category": self.category.name if self.category else None,
            "phone_model": self.phone_model.to_dict() if self.phone_model else None,
        }


class RepairJob(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True)            # e.g. R-0001
    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    phone_model_id = db.Column(db.Integer, db.ForeignKey("phone_model.id"), nullable=False)
    faults = db.Column(db.JSON, default=list)
    notes = db.Column(db.Text, default="")
    drop_off_slot = db.Column(db.String(60), default="")
    status = db.Column(db.String(30), nullable=False, default="booked")
    estimate = db.Column(db.Integer)                         # KES, may be set later
    deposit_paid = db.Column(db.Integer, default=0)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    phone_model = db.relationship("PhoneModel")
    product = db.relationship("Product")

    def to_dict(self):
        return {
            "id": self.id,
            "code": self.code,
            "customer_name": self.customer_name,
            "customer_phone": self.customer_phone,
            "phone_model": self.phone_model.to_dict(),
            "faults": self.faults or [],
            "notes": self.notes,
            "drop_off_slot": self.drop_off_slot,
            "status": self.status,
            "estimate": self.estimate,
            "deposit_paid": self.deposit_paid,
            "product": self.product.to_dict() if self.product else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }