import mysql.connector
from db.db import get_connection

try:
    conn = get_connection()
    cursor = conn.cursor()
    
    print("Connected to database successfully.")
    
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print("Tables:", tables)
    
    for (table_name,) in tables:
        print(f"\n--- {table_name} ---")
        cursor.execute(f"DESCRIBE {table_name}")
        for col in cursor.fetchall():
            print(col)
            
    conn.close()
except Exception as e:
    print(f"Error: {e}")
