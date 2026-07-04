# CaterPro — Catering Management System

A Flask + SQLite + Jinja2 web app to manage a catering business: customers,
menu items, staff, event bookings, and invoices.

## Features
- Admin login (Flask-Login)
- Customer management (CRUD)
- Menu management (CRUD)
- Staff management (CRUD)
- Event booking: pick a customer, date, guest count, menu items, and staff
- Auto-calculated cost (food cost + staff cost)
- Invoice generation with advance payment tracking and printable view
- Dashboard with quick stats

## Project Structure
```
catering_management_system/
├── app/
│   ├── __init__.py       # App factory, DB init, default admin seeding
│   ├── models.py         # SQLAlchemy models
│   ├── forms.py          # Flask-WTF forms
│   ├── routes.py         # All view functions (blueprint "main")
│   ├── templates/        # Jinja2 HTML templates
│   └── static/css/       # Stylesheet
├── config.py             # App configuration
├── run.py                # Entry point
└── requirements.txt
```

## Setup (VS Code)

1. **Open the folder in VS Code**
   `File > Open Folder...` → select `catering_management_system`.

2. **Create a virtual environment** (open VS Code's integrated terminal: `` Ctrl+` ``)
   ```bash
   python -m venv venv
   ```
   Activate it:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

   In VS Code, also select this interpreter: `Ctrl+Shift+P` → "Python: Select Interpreter" → choose the `venv` one.

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**
   ```bash
   python run.py
   ```
   Visit **http://127.0.0.1:5000** in your browser.

5. **Log in** with the auto-created admin account:
   - Username: `admin`
   - Password: `admin123`

   (Change this password logic in `app/__init__.py`'s `_seed_admin()` for real use — it's just a bootstrap default for development.)

## Typical Workflow
1. Add some **Customers** and **Menu Items** and **Staff** first.
2. Go to **Events → Book New Event**, pick the customer, date, menu items, and staff.
3. Open the event's detail page to see cost breakdown, or change its status.
4. Click **Generate / Edit Invoice** to record an advance payment and produce a printable invoice.

## Database
Uses SQLite by default — a file `catering.db` is auto-created next to `config.py`
the first time you run the app. No separate database server needed.

To reset all data, just stop the app and delete `catering.db`, then run again.

## Next Steps / Ideas to Extend
- Add role-based accounts (admin vs staff login)
- Add image uploads for menu items
- Export invoices as PDF (e.g. with `WeasyPrint` or `reportlab`)
- Add search/filter on customers and events
- Add a calendar view for events (e.g. FullCalendar.js)
- Add email/SMS notifications for event confirmations
- Move to PostgreSQL + deploy (Render/Railway/PythonAnywhere)
