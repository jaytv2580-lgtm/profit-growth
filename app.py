from flask import Flask, request, jsonify, render_template, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "business_system_secret"

# ================= DATABASE =================
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///business.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ================= SESSION CONFIG =================
app.permanent_session_lifetime = timedelta(days=7)

# ================= MODELS =================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(120), nullable=False)
    buying_price = db.Column(db.Float, nullable=False)
    selling_price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)

    user_id = db.Column(db.Integer, nullable=False)


class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    product_name = db.Column(db.String(120))
    quantity = db.Column(db.Integer)

    revenue = db.Column(db.Float)
    profit = db.Column(db.Float)

    user_id = db.Column(db.Integer, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)


with app.app_context():
    db.create_all()

# ================= PAGES =================
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    if not session.get("user_id"):
        return render_template("index.html")

    return render_template("dashboard.html", username=session.get("username"))

# ================= AUTH =================
import random

@app.route("/register", methods=["POST"])
def register():

    data = request.json
    username = data.get("username")
    password = data.get("password")

    existing = User.query.filter_by(username=username).first()

    if existing:

        # 🔥 generate suggestions
        suggestions = [
            f"{username}1",
            f"{username}123",
            f"{username}_dev",
            f"the_{username}",
            f"{username}{random.randint(10,99)}"
        ]

        return {
            "error": "Name already exists",
            "suggestions": suggestions
        }

    new_user = User(username=username, password=password)
    db.session.add(new_user)
    db.session.commit()

    return {"message": "registered"}


@app.route("/login", methods=["POST"])
def login():

    data = request.json
    print("LOGIN DATA:", data)   # 🔍 DEBUG

    user = User.query.filter_by(
        username=data.get("username"),
        password=data.get("password")
    ).first()

    if not user:
        return {"error": "Invalid details"}

    session["user_id"] = user.id
    session["username"] = user.username

    return {"message": "logged in"}

@app.route("/activity")
def activity():

    uid = session.get("user_id")

    if not uid:
        return {"days": []}

    today = datetime.now().date()

    result = []

    for i in range(29, -1, -1):
        day = today - timedelta(days=i)

        sales = Sale.query.filter(
            Sale.user_id == uid,
            Sale.date == day
        ).all()

        profit = sum(s.profit for s in sales) if sales else 0

        result.append({
            "date": str(day),
            "profit": round(profit, 2)
        })

    return {"days": result}

@app.route("/logout")
def logout():
    session.clear()
    return {"message": "logged out"}

# ================= PRODUCTS =================
@app.route("/add", methods=["POST"])
def add_product():
    uid = session.get("user_id")

    if not uid:
        return {"error": "not logged in"}

    data = request.get_json()

    if not data:
        return {"error": "no data sent"}

    # SAFE FIELD CHECK (fix KeyError)
    name = data.get("name")
    buying_price = data.get("buying_price")
    selling_price = data.get("selling_price")
    stock = data.get("stock")

    if not name or buying_price is None or selling_price is None or stock is None:
        return {"error": "missing fields"}

    product = Product(
        name=name,
        buying_price=float(buying_price),
        selling_price=float(selling_price),
        stock=int(stock),
        user_id=uid
    )

    db.session.add(product)
    db.session.commit()

    return {"message": "product added"}


@app.route("/products")
def get_products():
    uid = session.get("user_id")

    if not uid:
        return jsonify([])

    products = Product.query.filter_by(user_id=uid).all()

    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "buying_price": p.buying_price,
            "selling_price": p.selling_price,
            "stock": p.stock
        }
        for p in products
    ])



#=================DELETE PRODUCT=============
@app.route("/delete", methods=["POST"])
def delete_product():
    uid = session.get("user_id")
    data = request.json

    product = Product.query.filter_by(id=data["id"], user_id=uid).first()

    if not product:
        return {"error": "not found"}

    db.session.delete(product)
    db.session.commit()

    return {"message": "deleted"}

# ================EDIT PRODUCT=================
@app.route("/edit", methods=["POST"])
def edit_product():
    uid = session.get("user_id")
    data = request.json

    product = Product.query.filter_by(id=data["id"], user_id=uid).first()

    if not product:
        return {"error": "not found"}

    product.name = data["name"]
    product.buying_price = float(data["buying_price"])
    product.selling_price = float(data["selling_price"])
    product.stock = int(data["stock"])

    db.session.commit()

    return {"message": "updated"}

# ================= SELL SYSTEM =================
date = db.Column(db.Date, default=datetime.utcnow)
@app.route("/sell", methods=["POST"])
def sell():
    uid = session.get("user_id")
    if not uid:
        return {"error": "not logged in"}

    data = request.json

    product = Product.query.filter_by(id=data["id"], user_id=uid).first()

    if not product:
        return {"error": "product not found"}

    qty = int(data["quantity"])
    discount = float(data.get("discount", 0))

    if qty > product.stock:
        return {"error": "not enough stock"}

    revenue = product.selling_price * qty
    cost = product.buying_price * qty
    profit = revenue - cost - discount

    product.stock -= qty

    sale = Sale(
        product_name=product.name,
        quantity=qty,
        revenue=revenue,
        profit=profit,
        user_id=uid
    )

    db.session.add(sale)
    db.session.commit()

    return {
        "message": "sale successful",
        "revenue": revenue,
        "profit": profit,
        "remaining_stock": product.stock
    }

# ================= ANALYTICS =================
@app.route("/analytics")
def analytics():
    uid = session.get("user_id")

    if not uid:
        return {
            "inventory_value": 0,
            "revenue": 0,
            "profit": 0,
            "products_count": 0,
            "sales_count": 0
        }

    products = Product.query.filter_by(user_id=uid).all()
    sales = Sale.query.filter_by(user_id=uid).all()

    inventory_value = sum(p.buying_price * p.stock for p in products)
    revenue = sum(s.revenue for s in sales)
    profit = sum(s.profit for s in sales)

    return {
        "inventory_value": round(inventory_value, 2),
        "revenue": round(revenue, 2),
        "profit": round(profit, 2),
        "products_count": len(products),
        "sales_count": len(sales)
    }

from datetime import datetime

@app.route("/ai", methods=["POST"])
def ai():

    uid = session.get("user_id")
    data = request.json
    q = data["question"].lower()

    products = Product.query.filter_by(user_id=uid).all()
    sales = Sale.query.filter_by(user_id=uid).all()

    total_profit = sum(s.profit for s in sales) if sales else 0
    total_revenue = sum(s.revenue for s in sales) if sales else 0

    # 🕒 TIME GREETING
    hour = datetime.now().hour
    if hour < 12:
        greeting = "Good morning ☀️"
    elif hour < 18:
        greeting = "Good afternoon 🌤"
    else:
        greeting = "Good evening 🌙"

    # 🔹 GREETINGS
    if "hello" in q or "hi" in q:
        return {"answer": f"{greeting}! How can I help your business today?"}

    # 🔹 PROFIT
    if "profit" in q:
        return {"answer": f"Your total profit is {total_profit}"}

    # 🔹 REVENUE
    if "revenue" in q:
        return {"answer": f"Your total revenue is {total_revenue}"}

    # 🔹 PRODUCTS COUNT
    if "products" in q:
        return {"answer": f"You have {len(products)} products in stock"}

    # 🔹 SLOW STOCK
    slow = [p.name for p in products if p.stock > 20]
    if "slow" in q:
        return {"answer": f"Slow moving products: {slow}"}

    # 🔹 BEST DAY
    if "best" in q:
        best = max(sales, key=lambda x: x.profit) if sales else None
        return {"answer": f"Best sale profit: {best.profit if best else 0}"}

    # 🔹 WHEN QUESTION
    if "when" in q:
        last = sales[-1].date if sales else "No data"
        return {"answer": f"Last activity was on {last}"}

    # 🔹 DEFAULT SMART RESPONSE
    return {"answer": f"{greeting}, I can help with profit, revenue, stock, and performance."}

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)