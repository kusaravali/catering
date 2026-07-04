from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User, Customer, MenuItem, Staff, Event, EventMenuItem, Invoice
from app.forms import (
    LoginForm, CustomerForm, MenuItemForm, StaffForm, EventForm, InvoiceForm
)

main = Blueprint("main", __name__)


# ---------------------------------------------------------------------------
# AUTH
# ---------------------------------------------------------------------------
@main.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for("main.dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html", form=form)


@main.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.login"))


# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------
@main.route("/")
@login_required
def dashboard():
    stats = {
        "customers": Customer.query.count(),
        "menu_items": MenuItem.query.count(),
        "staff": Staff.query.count(),
        "events": Event.query.count(),
        "upcoming_events": Event.query.filter(Event.status.in_(["Pending", "Confirmed"])).count(),
    }
    recent_events = Event.query.order_by(Event.event_date.desc()).limit(5).all()
    return render_template("dashboard.html", stats=stats, recent_events=recent_events)


# ---------------------------------------------------------------------------
# CUSTOMERS
# ---------------------------------------------------------------------------
@main.route("/customers")
@login_required
def customers():
    all_customers = Customer.query.order_by(Customer.name).all()
    return render_template("customers.html", customers=all_customers)


@main.route("/customers/add", methods=["GET", "POST"])
@login_required
def add_customer():
    form = CustomerForm()
    if form.validate_on_submit():
        customer = Customer(
            name=form.name.data,
            phone=form.phone.data,
            email=form.email.data,
            address=form.address.data,
        )
        db.session.add(customer)
        db.session.commit()
        flash("Customer added successfully.", "success")
        return redirect(url_for("main.customers"))
    return render_template("add_customer.html", form=form)


@main.route("/customers/<int:customer_id>/delete", methods=["POST"])
@login_required
def delete_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    db.session.commit()
    flash("Customer deleted.", "info")
    return redirect(url_for("main.customers"))


# ---------------------------------------------------------------------------
# MENU ITEMS
# ---------------------------------------------------------------------------
@main.route("/menu")
@login_required
def menu():
    items = MenuItem.query.order_by(MenuItem.category, MenuItem.name).all()
    return render_template("menu.html", items=items)


@main.route("/menu/add", methods=["GET", "POST"])
@login_required
def add_menu_item():
    form = MenuItemForm()
    if form.validate_on_submit():
        item = MenuItem(
            name=form.name.data,
            category=form.category.data,
            price=form.price.data,
            description=form.description.data,
        )
        db.session.add(item)
        db.session.commit()
        flash("Menu item added.", "success")
        return redirect(url_for("main.menu"))
    return render_template("add_menu_item.html", form=form)


@main.route("/menu/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_menu_item(item_id):
    item = MenuItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    flash("Menu item deleted.", "info")
    return redirect(url_for("main.menu"))


# ---------------------------------------------------------------------------
# STAFF
# ---------------------------------------------------------------------------
@main.route("/staff")
@login_required
def staff():
    all_staff = Staff.query.order_by(Staff.name).all()
    return render_template("staff.html", staff=all_staff)


@main.route("/staff/add", methods=["GET", "POST"])
@login_required
def add_staff():
    form = StaffForm()
    if form.validate_on_submit():
        member = Staff(
            name=form.name.data,
            role=form.role.data,
            phone=form.phone.data,
            salary_per_event=form.salary_per_event.data or 0,
        )
        db.session.add(member)
        db.session.commit()
        flash("Staff member added.", "success")
        return redirect(url_for("main.staff"))
    return render_template("add_staff.html", form=form)


@main.route("/staff/<int:staff_id>/delete", methods=["POST"])
@login_required
def delete_staff(staff_id):
    member = Staff.query.get_or_404(staff_id)
    db.session.delete(member)
    db.session.commit()
    flash("Staff member deleted.", "info")
    return redirect(url_for("main.staff"))


# ---------------------------------------------------------------------------
# EVENTS (the core booking workflow)
# ---------------------------------------------------------------------------
@main.route("/events")
@login_required
def events():
    all_events = Event.query.order_by(Event.event_date.desc()).all()
    return render_template("events.html", events=all_events)


def _populate_event_choices(form):
    form.customer_id.choices = [(c.id, c.name) for c in Customer.query.order_by(Customer.name).all()]
    form.menu_items.choices = [(m.id, f"{m.name} (₹{m.price})") for m in MenuItem.query.order_by(MenuItem.name).all()]
    form.staff_ids.choices = [(s.id, f"{s.name} ({s.role})") for s in Staff.query.order_by(Staff.name).all()]


@main.route("/events/add", methods=["GET", "POST"])
@login_required
def add_event():
    form = EventForm()
    _populate_event_choices(form)

    if form.validate_on_submit():
        event = Event(
            customer_id=form.customer_id.data,
            event_type=form.event_type.data,
            event_date=form.event_date.data,
            venue=form.venue.data,
            guest_count=form.guest_count.data,
            status=form.status.data,
        )
        # assign selected staff
        event.staff = Staff.query.filter(Staff.id.in_(form.staff_ids.data)).all()
        db.session.add(event)
        db.session.flush()  # get event.id before adding menu lines

        # add selected menu items, quantity defaults to guest_count
        for menu_item_id in form.menu_items.data:
            line = EventMenuItem(
                event_id=event.id,
                menu_item_id=menu_item_id,
                quantity=form.guest_count.data,
            )
            db.session.add(line)

        db.session.commit()
        flash("Event booked successfully.", "success")
        return redirect(url_for("main.event_detail", event_id=event.id))

    return render_template("add_event.html", form=form)


@main.route("/events/<int:event_id>")
@login_required
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    return render_template("event_detail.html", event=event)


@main.route("/events/<int:event_id>/status/<string:new_status>", methods=["POST"])
@login_required
def update_event_status(event_id, new_status):
    event = Event.query.get_or_404(event_id)
    if new_status in ["Pending", "Confirmed", "Completed", "Cancelled"]:
        event.status = new_status
        db.session.commit()
        flash(f"Event marked as {new_status}.", "success")
    return redirect(url_for("main.event_detail", event_id=event.id))


@main.route("/events/<int:event_id>/delete", methods=["POST"])
@login_required
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    flash("Event deleted.", "info")
    return redirect(url_for("main.events"))


# ---------------------------------------------------------------------------
# INVOICES / BILLING
# ---------------------------------------------------------------------------
@main.route("/events/<int:event_id>/invoice", methods=["GET", "POST"])
@login_required
def generate_invoice(event_id):
    event = Event.query.get_or_404(event_id)
    invoice = event.invoice

    form = InvoiceForm(obj=invoice)
    if form.validate_on_submit():
        total = event.total_cost()
        if invoice is None:
            invoice = Invoice(
                event_id=event.id,
                total_amount=total,
                advance_paid=form.advance_paid.data or 0,
            )
            db.session.add(invoice)
        else:
            invoice.total_amount = total
            invoice.advance_paid = form.advance_paid.data or 0
        db.session.commit()
        flash("Invoice saved.", "success")
        return redirect(url_for("main.view_invoice", event_id=event.id))

    return render_template("generate_invoice.html", form=form, event=event)


@main.route("/events/<int:event_id>/invoice/view")
@login_required
def view_invoice(event_id):
    event = Event.query.get_or_404(event_id)
    if not event.invoice:
        flash("No invoice generated yet for this event.", "warning")
        return redirect(url_for("main.generate_invoice", event_id=event.id))
    return render_template("invoice.html", event=event, invoice=event.invoice)
