# KisanDirect — Farmer-to-Customer Marketplace

**KisanDirect** is a full-stack web application built with Python (Flask) and SQLite that connects farmers directly with customers. By removing middlemen, farmers can list their fresh produce at fair prices, and customers can purchase items in both retail (per kg) and bulk (quintal/ton/box) quantities.

---

## Key Features

### For Customers
* **Browse & Search:** Filter produce by category, Today's Deals, Bulk orders, or search directly by product name.
* **Flexible Buying Options:** Choose between retail (1 Kg) and bulk pricing with automatic discount calculation.
* **Shopping Cart & Checkout:** Add items with custom quantities, view real-time totals, and place orders with selectable payment methods (including COD).
* **Invoice & Order Tracking:** Automatic invoice generation after checkout and order status tracking.
* **Krishi-Mitra Chatbot:** Built-in interactive assistant (Demo Mode) to answer common queries about prices, farmers, and orders.

### For Farmers
* **Dedicated Farmer Dashboard:** Manage all listed farm products from a single interface.
* **Full Product CRUD:** Add, edit, and delete products with separate MRP, discounts, units, and available stock tracking.
* **Ownership Control:** Farmers can only modify or remove their own listings.

### For Admins
* **Admin Command Center:** View platform-wide users, listed products, and placed orders.
* **User Moderation:** Remove non-admin user accounts when needed.
* **Protected Admin Registration:** Separate secret-key-protected registration flow for authorized admins.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python, Flask |
| **Database & ORM** | SQLite, Flask-SQLAlchemy |
| **Authentication & Security** | Flask Sessions, Werkzeug Password Hashing |
| **Frontend** | HTML5, CSS3, JavaScript (Jinja2 Templates) |

---

## Project Structure

```text
KisanDirect/
├── app.py                # Main Flask application, models, and routes
├── requirements.txt      # Python dependencies
├── static/               # CSS stylesheets, scripts, and images
├── templates/            # Jinja2 HTML templates (home, dashboards, cart, invoice, etc.)
└── instance/             # Auto-generated SQLite database (kisandirect.db)
