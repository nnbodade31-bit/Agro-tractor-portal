import sqlite3
import os

db_path = os.path.join('instance', 'tractors.db')
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE tractor SET price_per_hour = 500, full_price = 4000 WHERE name = 'AgriMaster 2000'")
        cursor.execute("UPDATE tractor SET price_per_hour = 800, full_price = 6000 WHERE name = 'FieldKing Pro'")
        cursor.execute("UPDATE tractor SET price_per_hour = 1200, full_price = 9000 WHERE name = 'Titan X5'")
        conn.commit()
        print("Prices updated successfully.")
    except Exception as e:
        print("Error:", e)
    finally:
        conn.close()
else:
    print("Database not found.")
