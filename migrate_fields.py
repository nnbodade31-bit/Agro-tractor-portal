import sqlite3
import os

db_path = os.path.join('instance', 'tractors.db')
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN name VARCHAR(100) NOT NULL DEFAULT ''")
        cursor.execute("ALTER TABLE user ADD COLUMN phone_number VARCHAR(20) NOT NULL DEFAULT ''")
        cursor.execute("ALTER TABLE user ADD COLUMN state VARCHAR(50) NOT NULL DEFAULT ''")
        cursor.execute("ALTER TABLE user ADD COLUMN pincode VARCHAR(10) NOT NULL DEFAULT ''")
        conn.commit()
        print("Columns added successfully.")
    except Exception as e:
        print("Error:", e)
    finally:
        conn.close()
else:
    print("Database not found.")
