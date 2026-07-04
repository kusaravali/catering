from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, FloatField, IntegerField,
    SelectField, DateField, SelectMultipleField, TextAreaField
)
from wtforms.validators import DataRequired, Optional, NumberRange, Email


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])


class CustomerForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired()])
    phone = StringField("Phone Number", validators=[DataRequired()])
    email = StringField("Email", validators=[Optional(), Email()])
    address = TextAreaField("Address", validators=[Optional()])


class MenuItemForm(FlaskForm):
    name = StringField("Dish Name", validators=[DataRequired()])
    category = SelectField(
        "Category",
        choices=["Starter", "Main Course", "Dessert", "Beverage"],
        validators=[DataRequired()],
    )
    price = FloatField("Price per Plate (₹)", validators=[DataRequired(), NumberRange(min=0)])
    description = TextAreaField("Description", validators=[Optional()])


class StaffForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired()])
    role = SelectField(
        "Role",
        choices=["Chef", "Waiter", "Manager", "Helper"],
        validators=[DataRequired()],
    )
    phone = StringField("Phone Number", validators=[Optional()])
    salary_per_event = FloatField("Payment per Event (₹)", validators=[Optional(), NumberRange(min=0)])


class EventForm(FlaskForm):
    customer_id = SelectField("Customer", coerce=int, validators=[DataRequired()])
    event_type = StringField("Event Type (Wedding, Birthday...)", validators=[DataRequired()])
    event_date = DateField("Event Date", validators=[DataRequired()])
    venue = StringField("Venue", validators=[Optional()])
    guest_count = IntegerField("Guest Count", validators=[DataRequired(), NumberRange(min=1)])
    status = SelectField(
        "Status",
        choices=["Pending", "Confirmed", "Completed", "Cancelled"],
        validators=[DataRequired()],
    )
    menu_items = SelectMultipleField("Menu Items", coerce=int, validators=[Optional()])
    staff_ids = SelectMultipleField("Assign Staff", coerce=int, validators=[Optional()])


class InvoiceForm(FlaskForm):
    advance_paid = FloatField("Advance Paid (₹)", validators=[Optional(), NumberRange(min=0)])
