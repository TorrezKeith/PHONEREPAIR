from flask import Blueprint, jsonify, request
from models import Brand, Category, PhoneModel, Product

bp = Blueprint("products", __name__, url_prefix="/api")


@bp.get("/brands")
def list_brands():
    brands = Brand.query.order_by(Brand.name).all()
    return jsonify([b.to_dict(with_models=True) for b in brands])


@bp.get("/categories")
def list_categories():
    cats = Category.query.order_by(Category.name).all()
    return jsonify([c.to_dict() for c in cats])


@bp.get("/products")
def list_products():
    query = Product.query

    model_id = request.args.get("model_id", type=int)
    brand_id = request.args.get("brand_id", type=int)
    category_id = request.args.get("category_id", type=int)
    search = request.args.get("q", "").strip()

    if model_id:
        query = query.filter(Product.phone_model_id == model_id)
    if brand_id:
        query = query.join(PhoneModel, Product.phone_model_id == PhoneModel.id).filter(
            PhoneModel.brand_id == brand_id
        )
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    products = query.order_by(Product.name).all()
    return jsonify([p.to_dict() for p in products])


@bp.get("/products/<int:product_id>")
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())