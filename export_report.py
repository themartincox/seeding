
import sqlite3, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "brand_seeding.sqlite"
OUT = ROOT / "data" / "report.csv"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute("""SELECT created_at, domain, url, brand, location, service, indexed, serp_position, sentiment
               FROM conversations ORDER BY created_at DESC""")
rows = cur.fetchall()
headers = ["created_at","domain","url","brand","location","service","indexed","serp_position","sentiment"]

with open(OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow(headers)
    for r in rows: w.writerow(r)

print(f"Report written to {OUT}")
