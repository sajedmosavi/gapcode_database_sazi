import math
import os

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)
app.config.update(
    SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", "sqlite:///items.db"),
    SECRET_KEY=os.environ.get("SECRET_KEY") or os.urandom(32),
)
db = SQLAlchemy(app)


class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    value = db.Column(db.Float, nullable=False)


with app.app_context():
    db.create_all()


@app.get("/")
def index():
    items = db.session.scalars(db.select(Item).order_by(Item.id)).all()
    return render_template("index.html", items=items)


@app.post("/add")
def add_item():
    name = request.form.get("name", "").strip()
    raw_value = request.form.get("value", "").strip()
    try:
        value = float(raw_value.replace("٫", "."))
    except ValueError:
        value = math.nan

    if not name or len(name) > 120 or not math.isfinite(value):
        flash("یک نام حداکثر ۱۲۰ حرفی و یک عدد معتبر وارد کنید.", "danger")
    else:
        db.session.add(Item(name=name, value=value))
        db.session.commit()
        flash("مورد جدید ثبت شد.", "success")
    return redirect(url_for("index"), code=303)


@app.route("/delete/<int:id>", methods=["POST"])
def delete_item(id):
    item = db.get_or_404(Item, id)
    db.session.delete(item)
    db.session.commit()
    flash("مورد حذف شد.", "success")
    return redirect(url_for("index"), code=303)


if __name__ == "__main__":
    app.run()
