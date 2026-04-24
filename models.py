from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# ---------------- USER ----------------
id = db.Column(db.Integer, primary_key=True)
username = db.Column(db.String(100))
password = db.Column(db.String(100))

__table_args__ = (
    db.UniqueConstraint('username', 'password', name='unique_user_password'),
)

# ---------------- PRODUCT ----------------
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(120), nullable=False)
    buying_price = db.Column(db.Float, nullable=False)
    selling_price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)

    user_id = db.Column(db.Integer, nullable=False)

# ---------------- SALE ----------------
class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    product_name = db.Column(db.String(120))
    quantity = db.Column(db.Integer)

    revenue = db.Column(db.Float)
    profit = db.Column(db.Float)

    user_id = db.Column(db.Integer, nullable=False)

    date = db.Column(db.DateTime, default=datetime.utcnow)