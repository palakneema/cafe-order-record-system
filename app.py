import streamlit as st
import pandas as pd
from io import BytesIO
from database import (
    create_table,
    insert_order,
    fetch_orders,
    delete_order
)

# --------------------------------------------------
# Page Config (MUST be first Streamlit call)
# --------------------------------------------------
st.set_page_config(page_title="Cafe Order System", layout="wide")

# --------------------------------------------------
# FORCE CUSTOM CSS (Guaranteed to apply)
# --------------------------------------------------
st.markdown("""
<style>

/* -------- FORCE BACKGROUND -------- */
html, body, [class*="css"] {
    background-color: #f4f6f8 !important;
}

/* Main app background */
.stApp {
    background: linear-gradient(135deg, #fdfbfb, #ebedee) !important;
}

/* -------- TITLE -------- */
h1 {
    color: #1f2937 !important;
    text-align: center;
    font-weight: 800 !important;
    margin-bottom: 0 !important;
}

/* Subtitle */
.subtitle {
    text-align: center;
    color: #6b7280 !important;
    margin-bottom: 30px !important;
}

/* -------- CARDS -------- */
.card {
    background-color: #ffffff !important;
    padding: 24px !important;
    border-radius: 16px !important;
    box-shadow: 0 10px 25px rgba(0,0,0,0.1) !important;
    margin-bottom: 30px !important;
}

/* -------- INPUTS -------- */
input, select {
    border-radius: 8px !important;
}

/* -------- PRIMARY BUTTON -------- */
.stButton > button {
    background: linear-gradient(135deg, #2563eb, #1d4ed8) !important;
    color: white !important;
    border-radius: 10px !important;
    height: 42px !important;
    font-weight: 600 !important;
    border: none !important;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #1d4ed8, #1e40af) !important;
}

/* -------- DELETE BUTTON -------- */
.delete-btn button {
    background: linear-gradient(135deg, #ef4444, #dc2626) !important;
}

.delete-btn button:hover {
    background: linear-gradient(135deg, #dc2626, #b91c1c) !important;
}

/* -------- TABLE HEADER -------- */
.table-header {
    font-weight: 700 !important;
    color: #374151 !important;
}

/* -------- GRAND TOTAL -------- */
.total-box {
    background: linear-gradient(135deg, #ecfdf5, #d1fae5) !important;
    padding: 16px !important;
    border-radius: 12px !important;
    font-size: 20px !important;
    font-weight: 700 !important;
    color: #065f46 !important;
    text-align: right !important;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Title
# --------------------------------------------------
st.markdown("<h1>☕ Cafe Order Record System</h1>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Fast • Simple • Professional Billing</div>", unsafe_allow_html=True)

# --------------------------------------------------
# Initialize Database
# --------------------------------------------------
create_table()

# --------------------------------------------------
# Add Order Section
# --------------------------------------------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📝 Add New Order")

with st.form("order_form"):
    col1, col2, col3 = st.columns(3)

    with col1:
        item_name = st.selectbox(
            "Item",
            [
                "Cigarette", "Tea", "Manchurian", "Noodles",
                "Cold Drink", "Water Bottle", "Samosa",
                "Pizza", "Chilli Paneer", "Chinese Bhel"
            ]
        )

    with col2:
        quantity = st.number_input("Quantity", min_value=1, value=1)

    with col3:
        price = st.number_input("Price (₹)", min_value=0.0, step=1.0)

    submitted = st.form_submit_button("➕ Add Order")

if submitted:
    total_price = quantity * price
    insert_order(item_name, quantity, price, total_price)
    st.success("✅ Order added successfully!")

st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------
# Fetch Orders
# --------------------------------------------------
rows = fetch_orders()

columns = [
    "order_id",
    "item_name",
    "quantity",
    "price",
    "total_price",
    "created_at"
]

df = pd.DataFrame(rows, columns=columns)

# --------------------------------------------------
# Orders Table Section
# --------------------------------------------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📋 Orders List")

if not df.empty:

    header_cols = st.columns([1, 2, 1, 1, 1, 2, 1])
    headers = ["ID", "Item", "Qty", "Price", "Total", "Date", "Action"]

    for col, header in zip(header_cols, headers):
        col.markdown(f"<div class='table-header'>{header}</div>", unsafe_allow_html=True)

    for _, row in df.iterrows():
        col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 2, 1, 1, 1, 2, 1])

        col1.write(row["order_id"])
        col2.write(row["item_name"])
        col3.write(row["quantity"])
        col4.write(f"₹ {row['price']:.2f}")
        col5.write(f"₹ {row['total_price']:.2f}")
        col6.write(row["created_at"])

        with col7:
            st.markdown("<div class='delete-btn'>", unsafe_allow_html=True)
            if st.button("🗑️ Delete", key=row["order_id"]):
                delete_order(row["order_id"])
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    grand_total = df["total_price"].sum()
    st.markdown(
        f"<div class='total-box'>💰 Grand Total: ₹ {grand_total:.2f}</div>",
        unsafe_allow_html=True
    )

else:
    st.info("No orders yet.")

st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------
# Export to Excel
# --------------------------------------------------
def export_to_excel(dataframe):
    output = BytesIO()

    summary_row = {
        "order_id": "",
        "item_name": "TOTAL",
        "quantity": "",
        "price": "",
        "total_price": dataframe["total_price"].sum(),
        "created_at": ""
    }

    export_df = pd.concat([dataframe, pd.DataFrame([summary_row])])

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        export_df.to_excel(
            writer,
            index=False,
            sheet_name="Orders"
        )

    return output.getvalue()

if not df.empty:
    excel_data = export_to_excel(df)

    st.download_button(
        label="⬇️ Download Orders as Excel",
        data=excel_data,
        file_name="cafe_orders.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
