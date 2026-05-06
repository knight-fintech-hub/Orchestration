import pyodbc

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)

def fix_mapping():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        print("Dropping wrong user_id column...")
        cursor.execute("""
            IF EXISTS (
                SELECT * FROM sys.columns 
                WHERE object_id = OBJECT_ID('ttt_sessions') 
                AND name = 'user_id'
            )
            BEGIN
                ALTER TABLE ttt_sessions DROP COLUMN user_id;
            END
        """)
        
        print("Adding correct user_id (INT)...")
        cursor.execute("""
            ALTER TABLE ttt_sessions ADD user_id INT NULL;
        """)
        
        print("Adding Foreign Key constraint...")
        cursor.execute("""
            ALTER TABLE ttt_sessions
            ADD CONSTRAINT FK_ttt_sessions_users
            FOREIGN KEY (user_id) REFERENCES users(id);
        """)
        
        conn.commit()
        print("Successfully mapped ttt_sessions.user_id to users.id!")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    fix_mapping()
