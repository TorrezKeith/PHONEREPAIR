from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from extensions import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)   # lets the React app (another port) call this API
    db.init_app(app)

    from routes.products import bp as products_bp
    from routes.repairs import bp as repairs_bp

    app.register_blueprint(products_bp)
    app.register_blueprint(repairs_bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    with app.app_context():
        import models  # noqa: F401  (makes sure tables are registered)
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)