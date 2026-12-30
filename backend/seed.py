from app import app
from extensions import db
from models import Brand, Category, PhoneModel, Product

with app.app_context():
    db.drop_all()
    db.create_all()

    samsung = Brand(name="Samsung")
    apple = Brand(name="Apple")
    tecno = Brand(name="Tecno")
    db.session.add_all([samsung, apple, tecno])
    db.session.flush()

    a14 = PhoneModel(name="Galaxy A14", brand_id=samsung.id)
    iph11 = PhoneModel(name="iPhone 11", brand_id=apple.id)
    spark = PhoneModel(name="Spark 10", brand_id=tecno.id)
    db.session.add_all([a14, iph11, spark])

    screens = Category(name="Screens")
    batteries = Category(name="Batteries")
    ports = Category(name="Charging ports")
    db.session.add_all([screens, batteries, ports])
    db.session.flush()

    db.session.add_all([
        Product(name="Galaxy A14 screen", price=5500, stock=6, quality="Original",
                fitting_price=800, category_id=screens.id, phone_model_id=a14.id,
                description="Replacement screen for Samsung Galaxy A14."),
        Product(name="iPhone 11 battery", price=3200, stock=10, quality="Compatible",
                fitting_price=500, category_id=batteries.id, phone_model_id=iph11.id,
                description="Replacement battery for iPhone 11."),
        Product(name="Spark 10 charging port", price=900, stock=2, quality="Original",
                fitting_price=600, category_id=ports.id, phone_model_id=spark.id,
                description="Type-C charging port flex for Tecno Spark 10."),
    ])
    db.session.commit()
    print("Seeded.")