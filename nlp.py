"""NLP hissa: intent classification, slot extraction aur SQL."""
import re
import sqlite3
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from db import DB

HERE = Path(__file__).resolve().parent

def load(name):
    rows = [l.split("|", 1) for l in (HERE / name).read_text(encoding="utf-8").splitlines() if "|" in l]
    return [r[1] for r in rows], [r[0] for r in rows]

def normalize(text):
    text = re.sub(r"[^a-z0-9 ]", " ", text.lower())
    text = re.sub(r"([a-z])\1+", r"\1", text)  # sabbse -> sabse
    return " ".join(text.split())

class Parser:
    def __init__(self):
        x, y = load("train.txt")
        self.model = make_pipeline(
            TfidfVectorizer(preprocessor=normalize, analyzer="char_wb", ngram_range=(2, 4)),
            LogisticRegression(C=10, max_iter=3000))
        self.model.fit(x, y)

    def predict(self, question):
        probs = self.model.predict_proba([question])[0]
        prob = dict(zip(self.model.classes_, probs))
        intent = max(prob, key=prob.get)
        conf = float(prob[intent])
        if conf < 0.22:
            return "other", conf
        # Do matlab qareeb qareeb hon to andaza na lagao
        for group, (a, b) in PAIRS.items():
            if intent in (a, b) and abs(prob[a] - prob[b]) < 0.08:
                return group, conf
        return intent, conf

PAIRS = {"customer_ambig": ("customer_amount", "customer_visits"),
         "product_ambig": ("product_qty", "product_revenue")}

CHOICES = {
    "customer_ambig": {"Sab se zyada paise wala": "customer_amount",
                       "Sab se zyada dafa aane wala": "customer_visits"},
    "product_ambig": {"Sab se zyada quantity biki": "product_qty",
                      "Sab se zyada kamai di": "product_revenue"},
}

def period(question):
    t = normalize(question)
    previous = re.search(r"\b(pichl\w*|pishl\w*|last|guzishta)\b", t)
    def month(shift=""):
        return f"strftime('%Y-%m', s.sale_date) = strftime('%Y-%m','now','localtime'{shift})"
    def year(shift=""):
        return f"strftime('%Y', s.sale_date) = strftime('%Y','now','localtime'{shift})"
    if re.search(r"\b(aj|today)\b", t):
        return "aaj", "s.sale_date = date('now','localtime')"
    if re.search(r"\b(kal|yesterday)\b", t):
        return "kal", "s.sale_date = date('now','localtime','-1 day')"
    if re.search(r"\b(haft\w*|week)\b", t):
        if previous:
            return "pichla hafta", ("s.sale_date BETWEEN date('now','localtime','-13 days') "
                                    "AND date('now','localtime','-7 days')")
        return "pichle 7 din", "s.sale_date >= date('now','localtime','-6 days')"
    if re.search(r"\b(mah?in\w*|mahen\w*|month)\b", t):
        return ("pichla mahina", month(",'start of month','-1 month'")) if previous else ("is mahine", month())
    if re.search(r"\b(sal|year)\b", t):
        return ("pichla saal", year(",'-1 year'")) if previous else ("is saal", year())
    return "shuru se ab tak", "1=1"

def top_n(question):
    m = re.search(r"top\s*(\d+)|(\d+)\s*(?:sab|best|customer|product|cheez|log)", question.lower())
    return min(int(m.group(1) or m.group(2)), 20) if m else 1

CUSTOMER = ("SELECT c.name AS naam, {agg} FROM sales s JOIN customers c ON c.id = s.customer_id "
            "WHERE {w} GROUP BY c.id ORDER BY 2 DESC LIMIT {n}")
PRODUCT = ("SELECT p.name AS cheez, {agg} FROM sales s JOIN products p ON p.id = s.product_id "
           "WHERE {w} GROUP BY p.id ORDER BY 2 DESC LIMIT {n}")
SQL = {
    "customer_amount": (CUSTOMER, "SUM(s.amount) AS raqam"),
    "customer_visits": (CUSTOMER, "COUNT(DISTINCT s.sale_date) AS din_aaye"),
    "product_qty": (PRODUCT, "SUM(s.qty) AS quantity"),
    "product_revenue": (PRODUCT, "SUM(s.amount) AS raqam"),
    "total_sales": ("SELECT COALESCE(SUM(s.amount),0) AS kul_sale, COUNT(*) AS transactions "
                    "FROM sales s WHERE {w}", ""),
    "low_stock": ("SELECT name AS cheez, stock FROM products WHERE stock < 15 ORDER BY stock", ""),
}

def build_sql(intent, question):
    template, agg = SQL[intent]
    return template.format(agg=agg, w=period(question)[1], n=top_n(question))

def run_sql(sql):
    con = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)  # sirf read-only
    try:
        return pd.read_sql_query(sql, con)
    finally:
        con.close()
