"""Farzi dukaan ka SQLite database banata hai."""
import datetime as dt
import random
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "shop.db"

def build():
    if DB.exists():
        return
    random.seed(7)
    con = sqlite3.connect(DB)
    con.executescript("""
    CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, price INTEGER, stock INTEGER);
    CREATE TABLE sales(id INTEGER PRIMARY KEY, customer_id INTEGER, product_id INTEGER,
                       qty INTEGER, amount INTEGER, sale_date TEXT);
    """)
    names = ["Ahmed", "Sana", "Bilal", "Ayesha", "Usman", "Hira", "Zain", "Maria"]
    products = [("Chawal", 320, 40), ("Cheeni", 150, 8), ("Aata", 140, 60), ("Chai Patti", 450, 5),
                ("Ghee", 560, 25), ("Sabun", 90, 100), ("Doodh", 210, 12), ("Biscuit", 50, 200)]
    con.executemany("INSERT INTO customers(name) VALUES (?)", [(n,) for n in names])
    con.executemany("INSERT INTO products(name, price, stock) VALUES (?,?,?)", products)
    today = dt.date.today()
    days = [0] * 8 + [1] * 8 + [random.randint(2, 420) for _ in range(700)]
    for d in days:
        p = random.randrange(len(products))
        q = random.randint(1, 5)
        con.execute("INSERT INTO sales(customer_id, product_id, qty, amount, sale_date) VALUES (?,?,?,?,?)",
                    (random.randint(1, len(names)), p + 1, q, q * products[p][1],
                     (today - dt.timedelta(days=d)).isoformat()))
    con.commit()
    con.close()
