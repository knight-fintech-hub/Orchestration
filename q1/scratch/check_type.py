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
        
        cursor.execute("""
            SELECT 
                c.name AS column_name,
                t.name AS data_type,
                c.max_length,
                c.collation_name
            FROM sys.columns c
            JOIN sys.types t ON c.user_type_id = t.user_type_id
            WHERE c.object_id = OBJECT_ID('users') AND c.name = 'id'
            
            UNION ALL
            
            SELECT 
                c.name AS column_name,
                t.name AS data_type,
                c.max_length,
                c.collation_name
            FROM sys.columns c
            JOIN sys.types t ON c.user_type_id = t.user_type_id
            WHERE c.object_id = OBJECT_ID('ttt_sessions') AND c.name = 'user_id'
        """)
        
        print(cursor.fetchall())
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_schema()
