import pyodbc
import os

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)

def check_db():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        print("--- Sessions ---")
        cursor.execute("SELECT TOP 10 chat_id, username, created_at FROM ttt_sessions ORDER BY created_at DESC")
        for row in cursor.fetchall():
            print(f"ID: {row.chat_id}, User: {row.username}, Created: {row.created_at}")
            
        print("\n--- Message Counts per User ---")
        cursor.execute("SELECT username, COUNT(*) FROM ttt_sessions GROUP BY username")
        for row in cursor.fetchall():
            print(f"User: {row[0]}, Count: {row[1]}")
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_db()
