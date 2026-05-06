import pyodbc

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)

def migrate():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        print("Checking for 'username' column in 'ttt_sessions'...")
        cursor.execute("""
            IF NOT EXISTS (
                SELECT * FROM sys.columns 
                WHERE object_id = OBJECT_ID('ttt_sessions') 
                AND name = 'username'
            )
            BEGIN
                ALTER TABLE ttt_sessions 
                ADD username NVARCHAR(64) NOT NULL DEFAULT 'anonymous'
                print 'Added username column'
            END
            ELSE
            BEGIN
                print 'username column already exists'
            END
        """)
        conn.commit()
        print("Migration completed successfully.")
        conn.close()
    except Exception as e:
        print(f"Error during migration: {e}")

if __name__ == "__main__":
    migrate()
