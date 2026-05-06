import pyodbc

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)

def check_data():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users")
        print(f"Users count: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM loans")
        print(f"Loans count: {cursor.fetchone()[0]}")
        
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_data()
