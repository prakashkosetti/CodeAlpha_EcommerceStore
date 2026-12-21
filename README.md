# CodeAlpha_EcommerceStore

**Live demo:** https://prakashkosetti.pythonanywhere.com

Task 1 of the CodeAlpha Full Stack Development internship: a simple e-commerce store
built with **Django**, **HTML**, **CSS** and **JavaScript**. Database: SQLite.

## Screenshots

| Home | Cart |
|---|---|
| ![Home](screenshots/home.png) | ![Cart](screenshots/Cart_1.png) |

| Login | Create account |
|---|---|
| ![Login](screenshots/Login.png) | ![Create account](screenshots/Create%20Account.png) |

| My orders | Admin panel |
|---|---|
| ![My orders](screenshots/My%20Orders.png) | ![Admin](screenshots/admin.png) |

## Features
- Product listing with search and category filter
- Product details page (stock status, quantity picker, related products)
- Session-based shopping cart (add, change quantity, remove, stock limits)
- User registration, login and logout (Django auth)
- Checkout and order processing (stock is reduced inside a database transaction)
- Order history and order confirmation page (orders are private to each user)
- Admin panel to manage categories, products and orders
- Automated tests for the main flows

## Tech stack
Python, Django, SQLite, HTML, CSS, JavaScript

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

## Deployment
The live demo runs on PythonAnywhere. The deployed copy uses its own production
settings (`DEBUG = False`, its own secret key and allowed host).

## Notes
- Payment is "pay on delivery". No payment gateway is included.
- `DEBUG = True` and the secret key in this repo are for development only. Change both before deploying.
