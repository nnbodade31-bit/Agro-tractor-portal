import sqlite3
import os

db_path = os.path.join('instance', 'tractors.db')
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        # Check if they exist to prevent duplicates
        cursor.execute("SELECT name FROM tractor WHERE name = 'Classic Vintage 1950'")
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO tractor (name, type, price_per_hour, full_price, image, description, features, available)
                VALUES (
                    'Classic Vintage 1950', 'Vintage', 300, 2500, 'vintage_tractor.png', 
                    'A beautifully restored classic vintage tractor for specialized retro farm work or display.',
                    'Retro look, Manual transmission, Very durable', 1
                )
            """)

        cursor.execute("SELECT name FROM tractor WHERE name = 'EcoTract V1 (Electric)'")
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO tractor (name, type, price_per_hour, full_price, image, description, features, available)
                VALUES (
                    'EcoTract V1 (Electric)', 'Electric', 900, 7000, 'electric_tractor.png', 
                    'A modern, zero-emission electric tractor. Silent, efficient, and perfect for eco-friendly farming.',
                    'Zero emissions, Silent operation, Fast charging, Smart AI assist', 1
                )
            """)
        conn.commit()
        print("Tractors added successfully.")
    except Exception as e:
        print("Error:", e)
    finally:
        conn.close()
else:
    print("Database not found.")
