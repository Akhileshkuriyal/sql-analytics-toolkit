"""Generate a synthetic sample sales database."""

import sqlite3
from pathlib import Path

SCHEMA_AND_DATA = """
PRAGMA foreign_keys=ON;
CREATE TABLE customers(customer_id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL,
 city TEXT, email TEXT UNIQUE, created_at TEXT NOT NULL);
CREATE TABLE products(product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL,
 category TEXT NOT NULL, unit_price REAL NOT NULL CHECK(unit_price >= 0));
CREATE TABLE orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL
 REFERENCES customers(customer_id), order_date TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE order_items(order_item_id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL
 REFERENCES orders(order_id), product_id INTEGER NOT NULL REFERENCES products(product_id),
 quantity INTEGER NOT NULL CHECK(quantity > 0), unit_price REAL NOT NULL CHECK(unit_price >= 0));
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
INSERT INTO customers VALUES
(1,'Aarav Mehta','Delhi','aarav@example.test','2025-01-10'),
(2,'Diya Sharma','Mumbai','diya@example.test','2025-01-12'),
(3,'Kabir Rao','Bengaluru','kabir@example.test','2025-02-02'),
(4,'Meera Iyer','Chennai',NULL,'2025-02-11'),
(5,'Ishaan Das',NULL,'ishaan@example.test','2025-03-05');
INSERT INTO products VALUES
(1,'Laptop Stand','Accessories',1499),(2,'Wireless Mouse','Accessories',799),
(3,'Notebook','Stationery',120),(4,'Desk Lamp','Home Office',1899),(5,'Water Bottle','Lifestyle',499);
INSERT INTO orders VALUES
(1,1,'2025-03-01','delivered'),(2,2,'2025-03-02','delivered'),
(3,1,'2025-03-08','shipped'),(4,3,'2025-03-12','cancelled'),
(5,4,'2025-03-15','processing'),(6,5,'2025-03-18','delivered');
INSERT INTO order_items VALUES
(1,1,1,1,1499),(2,1,2,2,799),(3,2,3,5,120),(4,3,4,1,1899),
(5,4,5,2,499),(6,5,2,1,799),(7,6,1,1,1499);
"""


def create_sample_database(output: str | Path = "data/sample_database.db") -> Path:
    path = Path(output).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    connection = sqlite3.connect(path)
    try:
        connection.executescript(SCHEMA_AND_DATA)
        connection.commit()
    finally:
        connection.close()
    return path
