# CodeAlpha_EcommerceStore

Task 1 of the CodeAlpha Full Stack Development internship: a simple e-commerce store
built with **Django**, **HTML**, **CSS** and **JavaScript**. Database: SQLite.

## Features
- Product listing with search and category filter
- Product details page (stock status, quantity picker, related products)
- Session-based shopping cart (add, change quantity, remove, stock limits)
- User registration, login and logout (Django auth)
- Checkout and order processing (stock is reduced inside a database transaction)
- Order history and order confirmation page (orders are private to each user)
- Admin panel to manage categories, products and orders
- Automated tests for the main flows

## Run it locally

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt

python manage.py migrate
python manage.py seed               # loads 12 sample products
python manage.py createsuperuser    # optional: for /admin/
python manage.py runserver
```

Open http://127.0.0.1:8000/ (admin panel: http://127.0.0.1:8000/admin/).

Run the tests with `python manage.py test`.

## Project structure

```
config/                 Django settings and root URLs
store/
  models.py             Category, Product, Order, OrderItem
  cart.py               Session cart
  views.py, urls.py     Pages and cart/checkout logic
  forms.py              Register and checkout forms
  templates/            HTML templates
  static/store/         style.css and main.js
  management/commands/seed.py   Sample data
  tests.py
```

## Notes
- Payment is "pay on delivery". No payment gateway is included.
- `DEBUG = True` and the secret key are for development only. Change both before deploying.
