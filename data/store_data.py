import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Seed for reproducibility
np.random.seed(42)
random.seed(42)

STORES = [
    {"id": "shyam", "name": "Shyam General Stores", "owner": "Shyam Kumar", "is_own": True, "rating": 4.1, "location": "Main Bazaar Road"},
    {"id": "raju", "name": "Raju Kirana Store", "owner": "Raju Reddy", "is_own": False, "rating": 4.3, "location": "Gandhi Nagar"},
    {"id": "lakshmi", "name": "Lakshmi Provisions", "owner": "Lakshmi Devi", "is_own": False, "rating": 3.9, "location": "Market Street"},
    {"id": "srinu", "name": "Srinu General Stores", "owner": "Srinivas Rao", "is_own": False, "rating": 4.0, "location": "New Colony"},
    {"id": "balaji", "name": "Balaji Super Mart", "owner": "Balaji Sharma", "is_own": False, "rating": 4.5, "location": "Bus Stand Road"},
]

CATEGORIES = ["Rice & Grains", "Oils & Ghee", "Spices & Masala", "Pulses & Dals", "Snacks & Biscuits", "Beverages", "Personal Care", "Cleaning", "Dairy & Eggs", "Atta & Flour"]

PRODUCTS = [
    # Rice & Grains
    {"name": "Sona Masoori Rice 5kg", "category": "Rice & Grains", "base_price": 320},
    {"name": "Basmati Rice 1kg", "category": "Rice & Grains", "base_price": 120},
    {"name": "Ponni Rice 5kg", "category": "Rice & Grains", "base_price": 290},
    # Oils
    {"name": "Fortune Sunflower Oil 1L", "category": "Oils & Ghee", "base_price": 155},
    {"name": "Groundnut Oil 1L", "category": "Oils & Ghee", "base_price": 185},
    {"name": "Amul Ghee 500ml", "category": "Oils & Ghee", "base_price": 310},
    # Spices
    {"name": "MDH Chilli Powder 200g", "category": "Spices & Masala", "base_price": 75},
    {"name": "Turmeric Powder 200g", "category": "Spices & Masala", "base_price": 45},
    {"name": "Garam Masala 100g", "category": "Spices & Masala", "base_price": 65},
    # Pulses
    {"name": "Toor Dal 1kg", "category": "Pulses & Dals", "base_price": 145},
    {"name": "Chana Dal 1kg", "category": "Pulses & Dals", "base_price": 115},
    {"name": "Moong Dal 1kg", "category": "Pulses & Dals", "base_price": 135},
    # Snacks
    {"name": "Parle-G Biscuits 800g", "category": "Snacks & Biscuits", "base_price": 60},
    {"name": "Lays Chips 26g", "category": "Snacks & Biscuits", "base_price": 20},
    {"name": "Haldirams Mixture 200g", "category": "Snacks & Biscuits", "base_price": 80},
    # Beverages
    {"name": "Bru Coffee 200g", "category": "Beverages", "base_price": 185},
    {"name": "Tata Tea Gold 500g", "category": "Beverages", "base_price": 225},
    {"name": "Horlicks 500g", "category": "Beverages", "base_price": 280},
    # Personal Care
    {"name": "Colgate Toothpaste 200g", "category": "Personal Care", "base_price": 85},
    {"name": "Dove Soap 75g", "category": "Personal Care", "base_price": 55},
    {"name": "Clinic Plus Shampoo 340ml", "category": "Personal Care", "base_price": 175},
    # Cleaning
    {"name": "Surf Excel 1kg", "category": "Cleaning", "base_price": 195},
    {"name": "Vim Dishwash Bar 400g", "category": "Cleaning", "base_price": 50},
    {"name": "Phenyl 1L", "category": "Cleaning", "base_price": 65},
    # Dairy
    {"name": "Amul Milk 1L", "category": "Dairy & Eggs", "base_price": 66},
    {"name": "Curd 500g", "category": "Dairy & Eggs", "base_price": 35},
    {"name": "Eggs (12 pcs)", "category": "Dairy & Eggs", "base_price": 96},
    # Flour
    {"name": "Aashirvaad Atta 5kg", "category": "Atta & Flour", "base_price": 280},
    {"name": "Besan 500g", "category": "Atta & Flour", "base_price": 65},
    {"name": "Maida 1kg", "category": "Atta & Flour", "base_price": 42},
]

def get_competitor_price(base_price, store_id, competitive_factor):
    """Generate realistic competitor pricing with some variance."""
    factors = {
        "shyam": 1.0,
        "raju": 0.96 + random.uniform(-0.02, 0.04),
        "lakshmi": 1.02 + random.uniform(-0.03, 0.03),
        "srinu": 0.98 + random.uniform(-0.03, 0.03),
        "balaji": 0.94 + random.uniform(-0.02, 0.02),
    }
    price = base_price * factors.get(store_id, 1.0)
    return round(price, 0)

def generate_price_comparison():
    rows = []
    for product in PRODUCTS:
        for store in STORES:
            price = get_competitor_price(product["base_price"], store["id"], 1.0)
            discount = 0
            if store["id"] != "shyam" and random.random() < 0.2:
                discount = random.choice([5, 8, 10, 12, 15])
            rows.append({
                "product": product["name"],
                "category": product["category"],
                "store_id": store["id"],
                "store_name": store["name"],
                "is_own": store["is_own"],
                "price": price,
                "discount_pct": discount,
                "effective_price": round(price * (1 - discount/100), 0),
            })
    return pd.DataFrame(rows)

def generate_sales_data():
    rows = []
    today = datetime.now()
    for product in PRODUCTS:
        for day_offset in range(30):
            date = today - timedelta(days=day_offset)
            units = max(0, int(np.random.normal(8, 4)))
            rows.append({
                "date": date.date(),
                "product": product["name"],
                "category": product["category"],
                "units_sold": units,
                "revenue": units * product["base_price"],
            })
    return pd.DataFrame(rows)

def generate_customer_feedback():
    feedback_templates = [
        ("Prices are higher than {store}", 2),
        ("Good quality products", 4),
        ("Very helpful staff", 5),
        ("Should give discounts like {store}", 3),
        ("My go-to store!", 5),
        ("Sometimes out of stock", 3),
        ("Fresh products always available", 4),
        ("Better pricing needed for rice", 3),
        ("Convenient location", 4),
        ("Need more variety in snacks", 3),
    ]
    rows = []
    competitor_names = [s["name"] for s in STORES if not s["is_own"]]
    today = datetime.now()
    for i in range(40):
        template, rating = random.choice(feedback_templates)
        text = template.replace("{store}", random.choice(competitor_names))
        rows.append({
            "date": (today - timedelta(days=random.randint(0, 30))).date(),
            "feedback": text,
            "rating": rating,
            "sentiment": "positive" if rating >= 4 else ("neutral" if rating == 3 else "negative"),
        })
    return pd.DataFrame(rows).sort_values("date", ascending=False)

def generate_inventory_status():
    rows = []
    for product in PRODUCTS:
        stock = random.randint(0, 50)
        reorder_level = random.randint(5, 15)
        rows.append({
            "product": product["name"],
            "category": product["category"],
            "stock_units": stock,
            "reorder_level": reorder_level,
            "status": "Critical" if stock < reorder_level * 0.5 else ("Low" if stock < reorder_level else "OK"),
            "days_to_stockout": max(0, int(stock / max(1, random.uniform(0.5, 3)))),
        })
    return pd.DataFrame(rows)

def generate_market_trends():
    rows = []
    categories = CATEGORIES
    today = datetime.now()
    for cat in categories:
        base_demand = random.uniform(60, 100)
        for week in range(8):
            date = today - timedelta(weeks=week)
            demand = base_demand + random.uniform(-10, 10)
            rows.append({
                "week": date.strftime("W%W %Y"),
                "date": date.date(),
                "category": cat,
                "demand_index": round(demand, 1),
            })
    return pd.DataFrame(rows).sort_values("date")

# Pre-generate data
price_df = generate_price_comparison()
sales_df = generate_sales_data()
feedback_df = generate_customer_feedback()
inventory_df = generate_inventory_status()
trends_df = generate_market_trends()
stores_df = pd.DataFrame(STORES)
