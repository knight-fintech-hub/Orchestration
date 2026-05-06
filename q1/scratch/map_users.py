import pyodbc

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)

def map_users_to_sessions():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        print("Adding user_id to ttt_sessions...")
        cursor.execute("""
            IF NOT EXISTS (
                SELECT * FROM sys.columns 
                WHERE object_id = OBJECT_ID('ttt_sessions') 
                AND name = 'user_id'
            )
            BEGIN
                ALTER TABLE ttt_sessions 
                ADD user_id NVARCHAR(64) NULL;
                print 'user_id column added.'
            END
            ELSE
            BEGIN
                print 'user_id column already exists.'
            END
        """)
        
        print("Adding Foreign Key constraint...")
        cursor.execute("""
            IF NOT EXISTS (
                SELECT * FROM sys.foreign_keys 
                WHERE name = 'FK_ttt_sessions_users'
            )
            BEGIN
                ALTER TABLE ttt_sessions
                ADD CONSTRAINT FK_ttt_sessions_users
                FOREIGN KEY (user_id) REFERENCES users(id);
                print 'Foreign key FK_ttt_sessions_users added successfully.'
            END
            ELSE
            BEGIN
                print 'Foreign key already exists.'
            END
        """)
        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    map_users_to_sessions()
