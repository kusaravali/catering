from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(db.Model, UserMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Customer(db.Model):
    __tablename__ = "customers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    address = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    events = db.relationship("Event", backref="customer", cascade="all, delete-orphan")


class MenuItem(db.Model):
    __tablename__ = "menu_items"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # Starter, Main Course, Dessert, Beverage
    price = db.Column(db.Float, nullable=False)  # price per plate/unit
    description = db.Column(db.String(255))


class Staff(db.Model):
    __tablename__ = "staff"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # Chef, Waiter, Manager, Helper
    phone = db.Column(db.String(20))
    salary_per_event = db.Column(db.Float, default=0.0)


# Association table: which staff are assigned to which event
event_staff = db.Table(
    "event_staff",
    db.Column("event_id", db.Integer, db.ForeignKey("events.id"), primary_key=True),
    db.Column("staff_id", db.Integer, db.ForeignKey("staff.id"), primary_key=True),
)


class Event(db.Model):
    __tablename__ = "events"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=False)
    event_type = db.Column(db.String(80), nullable=False)  # Wedding, Birthday, Corporate, etc.
    event_date = db.Column(db.Date, nullable=False)
    venue = db.Column(db.String(255))
    guest_count = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.String(20), default="Pending")  # Pending, Confirmed, Completed, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    staff = db.relationship("Staff", secondary=event_staff, backref="events")
    menu_lines = db.relationship("EventMenuItem", backref="event", cascade="all, delete-orphan")
    invoice = db.relationship("Invoice", backref="event", uselist=False, cascade="all, delete-orphan")

    def food_cost(self):
        return sum(line.subtotal() for line in self.menu_lines)

    def staff_cost(self):
        return sum(s.salary_per_event for s in self.staff)

    def total_cost(self):
        return self.food_cost() + self.staff_cost()


class EventMenuItem(db.Model):
    """Line item: a menu item chosen for a specific event, with quantity (usually = guest_count)."""
    __tablename__ = "event_menu_items"
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_items.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)

    menu_item = db.relationship("MenuItem")

    def subtotal(self):
        return self.quantity * self.menu_item.price


class Invoice(db.Model):
    __tablename__ = "invoices"
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    advance_paid = db.Column(db.Float, default=0.0)
    generated_date = db.Column(db.DateTime, default=datetime.utcnow)

    def balance_due(self):
        return self.total_amount - self.advance_paid
