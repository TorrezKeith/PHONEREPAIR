from functools import wraps

from flask import Blueprint, current_app, jsonify, request
from extensions import db
from models import REPAIR_STATUSES, PhoneModel, Product, RepairJob

bp = Blueprint("repairs", __name__, url_prefix="/api/repairs")


def admin_required(fn):
    """Temporary protection: send header X-Admin-Key. Replaced by login later."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if request.headers.get("X-Admin-Key") != current_app.config["ADMIN_KEY"]:
            return jsonify({"error": "Not allowed"}), 401
        return fn(*args, **kwargs)
    return wrapper


def last_nine_digits(phone):
    digits = "".join(ch for ch in phone if ch.isdigit())
    return digits[-9:]


@bp.post("")
def create_repair():
    data = request.get_json(silent=True) or {}

    name = (data.get("customer_name") or "").strip()
    phone = (data.get("customer_phone") or "").strip()
    model_id = data.get("phone_model_id")
    faults = data.get("faults") or []

    if not name or not phone or not model_id or not faults:
        return jsonify({"error": "customer_name, customer_phone, phone_model_id and faults are required"}), 400
    if len(last_nine_digits(phone)) < 9:
        return jsonify({"error": "Enter a valid phone number"}), 400
    if not PhoneModel.query.get(model_id):
        return jsonify({"error": "Unknown phone model"}), 400

    product = None
    estimate = None
    product_id = data.get("product_id")
    if product_id:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({"error": "Unknown product"}), 400
        estimate = product.price + product.fitting_price

    job = RepairJob(
        customer_name=name,
        customer_phone=phone,
        phone_model_id=model_id,
        faults=faults,
        notes=(data.get("notes") or "").strip(),
        drop_off_slot=(data.get("drop_off_slot") or "").strip(),
        product_id=product.id if product else None,
        estimate=estimate,
    )
    db.session.add(job)
    db.session.flush()                      # gives us job.id
    job.code = f"R-{job.id:04d}"
    db.session.commit()

    return jsonify(job.to_dict()), 201


@bp.get("/track")
def track_repair():
    code = (request.args.get("code") or "").strip().upper()
    phone = request.args.get("phone") or ""

    job = RepairJob.query.filter_by(code=code).first()
    # Same message for both failures so codes cannot be guessed
    if not job or last_nine_digits(job.customer_phone) != last_nine_digits(phone):
        return jsonify({"error": "No repair found with that code and phone number"}), 404

    return jsonify(job.to_dict())


@bp.get("")
@admin_required
def list_repairs():
    query = RepairJob.query
    status = request.args.get("status")
    if status:
        query = query.filter_by(status=status)
    jobs = query.order_by(RepairJob.created_at.desc()).all()
    return jsonify([j.to_dict() for j in jobs])


@bp.patch("/<int:job_id>")
@admin_required
def update_repair(job_id):
    job = RepairJob.query.get_or_404(job_id)
    data = request.get_json(silent=True) or {}

    if "status" in data:
        if data["status"] not in REPAIR_STATUSES:
            return jsonify({"error": f"status must be one of {REPAIR_STATUSES}"}), 400
        job.status = data["status"]
        # TODO later: send the customer an SMS here
    if "estimate" in data:
        job.estimate = data["estimate"]
    if "deposit_paid" in data:
        job.deposit_paid = data["deposit_paid"]

    db.session.commit()
    return jsonify(job.to_dict())