import pyodbc

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)

def rebuild_users():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        # 1. Clean up existing data to allow schema changes
        print("Clearing dependent tables...")
        cursor.execute("DELETE FROM loans")
        cursor.execute("DELETE FROM users")
        
        # 2. Drop existing foreign keys
        print("Dropping foreign keys...")
        try:
            cursor.execute("ALTER TABLE loans DROP CONSTRAINT FK__loans__borrower___7C3A67EB")
        except Exception:
            pass # Might not exist or have a different name
            
        try:
            cursor.execute("ALTER TABLE ttt_sessions DROP CONSTRAINT FK_ttt_sessions_users")
        except Exception:
            pass
            
        # 3. Drop existing users table
        print("Dropping users table...")
        cursor.execute("IF OBJECT_ID('users', 'U') IS NOT NULL DROP TABLE users")
        
        # 4. Create new users table exactly as requested
        print("Creating new users table...")
        cursor.execute("""
            CREATE TABLE users (
                id          NVARCHAR(64)  PRIMARY KEY,
                username    NVARCHAR(128) NOT NULL,
                useremail   NVARCHAR(256) NOT NULL UNIQUE,
                timestamp   DATETIME      NOT NULL DEFAULT GETDATE()
            )
        """)
        
        # 5. Fix ttt_sessions.user_id data type
        print("Fixing ttt_sessions...")
        cursor.execute("""
            IF EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('ttt_sessions') AND name = 'user_id')
            BEGIN
                ALTER TABLE ttt_sessions DROP COLUMN user_id
            END
        """)
        cursor.execute("ALTER TABLE ttt_sessions ADD user_id NVARCHAR(64) NULL")
        cursor.execute("ALTER TABLE ttt_sessions ADD CONSTRAINT FK_ttt_sessions_users FOREIGN KEY (user_id) REFERENCES users(id)")
        
        # 6. Fix loans table foreign key
        print("Fixing loans...")
        cursor.execute("""
            IF EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('loans') AND name = 'borrower_id')
            BEGIN
                ALTER TABLE loans DROP COLUMN borrower_id
            END
        """)
        cursor.execute("ALTER TABLE loans ADD borrower_id NVARCHAR(64) NULL")
        cursor.execute("ALTER TABLE loans ADD CONSTRAINT FK_loans_users FOREIGN KEY (borrower_id) REFERENCES users(id)")
        
        conn.commit()
        print("Successfully rebuilt users table and mappings!")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    rebuild_users()
