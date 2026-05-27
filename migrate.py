import sqlite3
import os

db_path = os.path.join('instance', 'tractors.db')
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN email VARCHAR(120) NOT NULL DEFAULT 'temp@example.com'")
        conn.commit()
        print("Column added successfully.")
    except Exception as e:
        print("Error:", e)
    finally:
        conn.close()
else:
    print("Database not found.")
