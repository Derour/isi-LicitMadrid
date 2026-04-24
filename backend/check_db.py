import sqlite3
import os

db_path = 'licitaciones.db'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, fecha_publicacion, fecha_fin_oferta FROM licitaciones LIMIT 10")
    rows = cursor.fetchall()
    for row in rows:
        print(row)
    conn.close()
else:
    print("Database not found")
