from fastapi import FastAPI, HTTPException
import sqlite3
import pandas as pd

app = FastAPI(title="Supply Chain Analytics API")

# -------------------------------
# DB CONNECTION
# -------------------------------
def get_connection():
    return sqlite3.connect("supply_chain.db")

# -------------------------------
# QUERY RUNNER
# -------------------------------
def run_query(query):
    try:
        with get_connection() as conn:
            df = pd.read_sql(query, conn)
        return df
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# -------------------------------
# DELIVERY KPI
# -------------------------------
@app.get("/delivery-kpi")
def delivery_kpi():
    df = run_query("""
        SELECT Delivery_Status, COUNT(*) as count
        FROM orders
        GROUP BY Delivery_Status
    """)

    total = df['count'].sum()
    on_time = df[df['Delivery_Status'] == 'On-Time']['count'].sum()

    return {
        "data": {
            "on_time_percentage": round((on_time / total) * 100, 2) if total > 0 else 0,
            "total_orders": int(total)
        }
    }

# -------------------------------
# SALES
# -------------------------------
@app.get("/sales-by-region")
def sales_by_region():
    df = run_query("""
        SELECT Region, SUM(Sales) as total_sales
        FROM orders
        GROUP BY Region
        ORDER BY total_sales DESC
    """)
    return {"data": df.to_dict(orient="records")}

# -------------------------------
# DELAYS
# -------------------------------
@app.get("/delay-by-region")
def delay_by_region():
    df = run_query("""
        SELECT Region, COUNT(*) as delayed_orders
        FROM orders
        WHERE Delivery_Status = 'Delayed'
        GROUP BY Region
        ORDER BY delayed_orders DESC
    """)
    return {"data": df.to_dict(orient="records")}

# -------------------------------
# TREND
# -------------------------------
@app.get("/orders-trend")
def orders_trend():
    df = run_query("""
        SELECT strftime('%Y-%m', "Order Date") as month,
               COUNT(*) as total_orders
        FROM orders
        GROUP BY month
        ORDER BY month
    """)
    return {"data": df.to_dict(orient="records")}

# -------------------------------
# DELIVERY PERF
# -------------------------------
@app.get("/delivery-performance")
def delivery_performance():
    df = run_query("""
        SELECT Delivery_Status, COUNT(*) as count
        FROM orders
        GROUP BY Delivery_Status
    """)
    return {"data": df.to_dict(orient="records")}

# -------------------------------
# INVENTORY
# -------------------------------
@app.get("/inventory-status")
def inventory_status():
    df = run_query("""
        SELECT Low_Stock, COUNT(*) as count
        FROM orders
        GROUP BY Low_Stock
    """)
    return {"data": df.to_dict(orient="records")}

# -------------------------------
# LOW STOCK
# -------------------------------
@app.get("/low-stock-items")
def low_stock_items():
    df = run_query("""
        SELECT Category, COUNT(*) as low_stock_count
        FROM orders
        WHERE Low_Stock = 'Low'
        GROUP BY Category
        ORDER BY low_stock_count DESC
    """)
    return {"data": df.to_dict(orient="records")}

# -------------------------------
# PROFIT
# -------------------------------
@app.get("/profit-by-category")
def profit_by_category():
    df = run_query("""
        SELECT Category, SUM(Profit) as total_profit
        FROM orders
        GROUP BY Category
        ORDER BY total_profit DESC
    """)
    return {"data": df.to_dict(orient="records")}

# -------------------------------
# HEALTH CHECK
# -------------------------------
@app.get("/")
def home():
    return {"message": "API Running 🚀"}