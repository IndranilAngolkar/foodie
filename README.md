# Foodie - Food Ordering Website (Demo)

A Zomato-style food ordering app built with Django, MySQL, Bootstrap and Django REST Framework.

## Screenshots

| Home | Menu |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Menu](docs/screenshots/menu.png) |

| Cart | Owner dashboard |
|---|---|
| ![Cart](docs/screenshots/cart.png) | ![Dashboard](docs/screenshots/dashboard.png) |

### Mobile view
<img src="docs/screenshots/mobile.png" width="300" alt="Mobile view">

## Features
- Browse restaurants, search and filter (cuisine, veg mode, rating, delivery time)
- Sign up / login, cart, checkout with saved address
- Order history and order status tracking
- Reviews and ratings (only after delivery)
- Restaurant owner dashboard: manage orders and menu
- REST API: `/api/restaurants/`, `/api/restaurants/<id>/`, `/api/my-orders/`
- My Profile page with a saved delivery address
- Reorder a previous order with one click

## Setup
1. Install Python 3.12+ and MySQL Server.
2. Create a database in MySQL:
   `CREATE DATABASE foodie_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`
3. Clone the project and create a virtual environment:
   ```
   git clone https://github.com/IndranilAngolkar/foodie.git
   cd foodie
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and fill in your MySQL password.
5. Create the tables and load sample data (Windows: run `set PYTHONUTF8=1` first):
   ```
   python manage.py migrate
   python manage.py loaddata sample_data.json
   python manage.py createsuperuser
   ```
6. Run: `python manage.py runserver` and open http://127.0.0.1:8000

## Owner dashboard
In `/admin`, set a user as the **Owner** of a restaurant. That user then sees
"Restaurant Dashboard" in their account menu.

## Tests
`python manage.py test`