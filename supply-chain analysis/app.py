import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# -------------------------------
# CONFIG
# -------------------------------
BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Supply Chain Dashboard",
    layout="wide"
)

# -------------------------------
# HEADER
# -------------------------------
st.markdown("""
# 📦 Supply Chain Intelligence Dashboard
### Real-Time Analytics & Business Insights
""")

# -------------------------------
# FETCH DATA
# -------------------------------
try:
    kpi = requests.get(f"{BASE_URL}/delivery-kpi").json()["data"]
    sales = pd.DataFrame(requests.get(f"{BASE_URL}/sales-by-region").json()["data"])
    delivery = pd.DataFrame(requests.get(f"{BASE_URL}/delivery-performance").json()["data"])
    delay_region = pd.DataFrame(requests.get(f"{BASE_URL}/delay-by-region").json()["data"])
    trend = pd.DataFrame(requests.get(f"{BASE_URL}/orders-trend").json()["data"])
    inventory = pd.DataFrame(requests.get(f"{BASE_URL}/inventory-status").json()["data"])
    low_stock = pd.DataFrame(requests.get(f"{BASE_URL}/low-stock-items").json()["data"])
    profit = pd.DataFrame(requests.get(f"{BASE_URL}/profit-by-category").json()["data"])

except:
    st.error("⚠️ Backend not running")
    st.stop()

# -------------------------------
# KPI SECTION
# -------------------------------
st.markdown("## 📊 Key Metrics")

col1, col2, col3 = st.columns(3)

total_sales = int(sales["total_sales"].sum())
on_time = kpi["on_time_percentage"]
total_orders = kpi["total_orders"]

col1.metric("🚚 On-Time Delivery", f"{on_time}%")
col2.metric("📦 Total Orders", total_orders)
col3.metric("💰 Revenue", f"{total_sales:,}")

st.divider()

# -------------------------------
# FILTER
# -------------------------------
st.markdown("## 🔍 Filters")

region_filter = st.selectbox("Select Region", ["All"] + list(sales["Region"]))

if region_filter != "All":
    sales = sales[sales["Region"] == region_filter]
    delay_region = delay_region[delay_region["Region"] == region_filter]

# -------------------------------
# BUSINESS OVERVIEW
# -------------------------------
st.markdown("## 📈 Business Overview")

colA, colB = st.columns(2)

with colA:
    fig = px.bar(
        sales,
        x="Region",
        y="total_sales",
        title="Revenue by Region",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

with colB:
    fig = px.bar(
        delay_region,
        x="Region",
        y="delayed_orders",
        title="Delayed Orders by Region",
        color="delayed_orders",
        color_continuous_scale="Reds"
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# TRENDS + PROFIT
# -------------------------------
st.markdown("## 📊 Trends & Profitability")

colC, colD = st.columns(2)

with colC:
    trend["month"] = pd.to_datetime(trend["month"])
    fig = px.line(
        trend,
        x="month",
        y="total_orders",
        title="Order Trend Over Time",
        markers=True
    )
    st.plotly_chart(fig, use_container_width=True)

with colD:
    fig = px.bar(
        profit,
        x="total_profit",
        y="Category",
        orientation='h',
        title="Profit by Category",
        color="total_profit"
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# OPERATIONS
# -------------------------------
st.markdown("## 🚚 Operations & Inventory")

colE, colF = st.columns(2)

with colE:
    fig = px.pie(
        delivery,
        names="Delivery_Status",
        values="count",
        hole=0.5,
        title="Delivery Performance"
    )
    st.plotly_chart(fig, use_container_width=True)

with colF:
    fig = px.pie(
        inventory,
        names="Low_Stock",
        values="count",
        title="Inventory Health"
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# ALERTS
# -------------------------------
st.markdown("## ⚠️ Inventory Alerts")
st.dataframe(low_stock, use_container_width=True)

# -------------------------------
# 🧠 INSIGHTS SECTION (TOP 1%)
# -------------------------------
st.markdown("## 🧠 Key Insights & Business Interpretation")

delay_rate = 100 - on_time

top_delay_region = delay_region.iloc[0]["Region"] if not delay_region.empty else "N/A"
top_profit_category = profit.iloc[0]["Category"] if not profit.empty else "N/A"

st.info(f"""
🚚 **{delay_rate}% of deliveries are delayed** → Indicates inefficiencies in logistics operations  

🌍 **{top_delay_region} region has highest delays** → Suggests regional bottlenecks or high demand pressure  

📦 **Low stock detected across categories** → Risk of stockouts affecting fulfillment  

📈 **Order trends show demand variation over time** → Requires scaling operations  

💰 **{top_profit_category} is the most profitable category** → Opportunity to prioritize high-margin products  
""")

# -------------------------------
# 💡 RECOMMENDATIONS (ELITE LEVEL)
# -------------------------------
st.markdown("## 💡 Recommendations")

st.success("""
• Improve delivery routing and logistics optimization to reduce delays  
• Focus on high-delay regions for operational improvements  
• Maintain buffer stock for frequently low-stock categories  
• Scale infrastructure based on demand trends  
• Invest more in high-profit product categories  
""")

# -------------------------------
# FOOTER
# -------------------------------
st.divider()
st.caption("🚀 Built by Ananya | End-to-End Supply Chain Analytics System")