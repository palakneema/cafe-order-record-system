import sqlite3

DB_NAME = "cafe_orders.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            total_price REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

def insert_order(item_name, quantity, price, total_price):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO orders (item_name, quantity, price, total_price)
        VALUES (?, ?, ?, ?)
    """, (item_name, quantity, price, total_price))

    conn.commit()
    conn.close()

def fetch_orders():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM orders
        ORDER BY created_at DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows

def delete_order(order_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM orders WHERE order_id = ?",
        (order_id,)
    )

    conn.commit()
    conn.close()
