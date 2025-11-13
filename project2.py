#!/usr/bin/env python3
"""project2.py
PySpark analysis script for Sales Trend and Return Rate Analysis.
Run with: python project2.py --data-dir data
"""
import argparse, os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as _sum, count, to_date, month, year, expr
from pyspark.sql.functions import concat_ws, lit
import matplotlib.pyplot as plt
import pandas as pd

def start_spark(app_name='ecom-analysis'):
    spark = SparkSession.builder         .appName(app_name)         .master('local[*]')         .getOrCreate()
    return spark

def load_data(spark, data_dir):
    orders = spark.read.option('header', True).csv(os.path.join(data_dir, 'orders.csv'), inferSchema=True)
    products = spark.read.option('header', True).csv(os.path.join(data_dir, 'products.csv'), inferSchema=True)
    users = spark.read.option('header', True).csv(os.path.join(data_dir, 'users.csv'), inferSchema=True)
    return orders, products, users

def analysis(spark, orders, products, users, outdir):
    orders = orders.withColumn('order_date', to_date(col('order_date')))
    orders = orders.withColumn('revenue', col('price') * col('quantity'))

    # Total revenue by category
    orders_products = orders.join(products, 'product_id')
    revenue_by_cat = orders_products.groupBy('category').agg(_sum('revenue').alias('total_revenue')).orderBy(col('total_revenue').desc())
    revenue_by_cat.show(truncate=False)

    # Monthly sales trend
    monthly = orders.withColumn('year', year(col('order_date'))).withColumn('month', month(col('order_date')))
    monthly_rev = monthly.groupBy('year', 'month').agg(_sum('revenue').alias('monthly_revenue')).orderBy('year', 'month')
    monthly_pd = monthly_rev.toPandas().sort_values(['year', 'month'])
    # Plot and save
    monthly_pd['ym'] = monthly_pd['year'].astype(str) + '-' + monthly_pd['month'].astype(str)
    plt.figure(figsize=(10,5))
    plt.plot(monthly_pd['ym'], monthly_pd['monthly_revenue'])
    plt.xticks(rotation=45)
    plt.tight_layout()
    os.makedirs(outdir, exist_ok=True)
    plot_path = os.path.join(outdir, 'monthly_sales_trend.png')
    plt.savefig(plot_path)
    print(f"Saved monthly sales trend to {plot_path}")

    # Return rate by category
    returns = orders_products.groupBy('category').agg(
        (_sum(expr('case when is_returned=1 then price*quantity else 0 end'))).alias('returned_value'),
        count('*').alias('total_orders'),
        _sum('revenue').alias('total_revenue')
    )
    returns = returns.withColumn('return_rate_order_pct', (returns['returned_value']/returns['total_revenue'])*100)
    returns.show(truncate=False)

    # Top 5 users by spend
    user_spend = orders.groupBy('user_id').agg(_sum('revenue').alias('total_spend')).orderBy(col('total_spend').desc()).limit(5)
    user_spend.show(truncate=False)

    # Category with highest return rate
    returns_order = orders_products.groupBy('category').agg(
        (_sum(expr('case when is_returned=1 then 1 else 0 end'))).alias('returned_count'),
        count('*').alias('order_count')
    )
    returns_order = returns_order.withColumn('return_rate_pct', (returns_order['returned_count']/returns_order['order_count'])*100)
    returns_order.orderBy(col('return_rate_pct').desc()).show(1, truncate=False)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default='data', help='directory with orders.csv, products.csv, users.csv')
    parser.add_argument('--outdir', default='output', help='where to write outputs')
    args = parser.parse_args()

    spark = start_spark()
    orders, products, users = load_data(spark, args.data_dir)
    analysis(spark, orders, products, users, args.outdir)
    spark.stop()

if __name__ == '__main__':
    main()
