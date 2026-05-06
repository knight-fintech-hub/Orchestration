import pyodbc

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)

def check_schema():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        print("--- Table Schema for ttt_sessions ---")
        cursor.execute("EXEC sp_help 'ttt_sessions'")
        # sp_help returns multiple result sets
        while True:
            rows = cursor.fetchall()
            for row in rows:
                print(row)
            if not cursor.nextset():
                break
            print("-" * 20)
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_schema()
