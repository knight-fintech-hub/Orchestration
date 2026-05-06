import pyodbc

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=KFTAPPSVR\\KFTSQLSVR;"
    "DATABASE=PY_DB;"
    "UID=ds.user;"
    "PWD=ds@12435"
)

def create_users_table():
    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()
        
        print("Creating users table...")
        cursor.execute("""
            IF NOT EXISTS (
                SELECT * FROM sysobjects WHERE name='users' AND xtype='U'
            )
            BEGIN
                CREATE TABLE users (
                    id          NVARCHAR(64)  PRIMARY KEY,
                    username    NVARCHAR(128) NOT NULL,
                    useremail   NVARCHAR(256) NOT NULL UNIQUE,
                    timestamp   DATETIME      NOT NULL DEFAULT GETDATE()
                )
                print 'Users table created successfully.'
            END
            ELSE
            BEGIN
                print 'Users table already exists.'
            END
        """)
        conn.commit()
        
        # NOTE: Mapping users.id to ttt_conversations.chat_id is structurally 
        # problematic because chat_id represents a session, not a user. 
        # A single user will have multiple chat_ids. 
        # If we add a FK from chat_id to users.id, it will break because chat_id is a UUID.
        
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_users_table()
