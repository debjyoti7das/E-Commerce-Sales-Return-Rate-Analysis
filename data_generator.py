#!/usr/bin/env python3
"""data_generator.py
Generate mock orders, products and users CSVs for the analysis.

Usage:
    python data_generator.py --rows 100000 --outdir data
"""
import argparse, os, random
from faker import Faker
import pandas as pd
from datetime import datetime, timedelta
fake = Faker()

def generate_products(n_products=500):
    categories = ['Electronics', 'Clothing', 'Home', 'Sports', 'Toys', 'Beauty']
    products = []
    for i in range(1, n_products+1):
        products.append({
            'product_id': i,
            'name': fake.word().title() + " " + fake.word().title(),
            'category': random.choice(categories)
        })
    return pd.DataFrame(products)

def generate_users(n_users=20000):
    users = []
    for i in range(1, n_users+1):
        users.append({
            'user_id': i,
            'location': fake.city(),
            'signup_date': fake.date_between(start_date='-3y', end_date='today').isoformat()
        })
    return pd.DataFrame(users)

def generate_orders(n_rows=100000, n_products=500, n_users=20000):
    orders = []
    start = datetime.now() - timedelta(days=365*2)  # last 2 years
    for i in range(1, n_rows+1):
        order_date = start + timedelta(days=random.randint(0, 365*2))
        price = round(random.uniform(50, 2000), 2)
        qty = random.randint(1, 5)
        is_returned = 1 if random.random() < 0.08 else 0  # ~8% return rate baseline
        orders.append({
            'order_id': i,
            'user_id': random.randint(1, n_users),
            'product_id': random.randint(1, n_products),
            'order_date': order_date.date().isoformat(),
            'price': price,
            'quantity': qty,
            'is_returned': is_returned
        })
    return pd.DataFrame(orders)

def main(args):
    os.makedirs(args.outdir, exist_ok=True)
    products = generate_products()
    users = generate_users()
    orders = generate_orders(n_rows=args.rows, n_products=len(products), n_users=len(users))
    products.to_csv(os.path.join(args.outdir, 'products.csv'), index=False)
    users.to_csv(os.path.join(args.outdir, 'users.csv'), index=False)
    orders.to_csv(os.path.join(args.outdir, 'orders.csv'), index=False)
    print(f"Wrote products.csv, users.csv, orders.csv to {args.outdir}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--rows', type=int, default=100000)
    parser.add_argument('--outdir', type=str, default='data')
    args = parser.parse_args()
    main(args)
