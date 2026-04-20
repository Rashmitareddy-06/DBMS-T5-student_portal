import pymysql

with open('database/schema.sql', 'r') as f:
    sql_script = f.read()

try:
    # Connect without specifying database first
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='root'
    )
    
    with connection.cursor() as cursor:
        print("Executing schema.sql...")
        # Split statements by semicolon and execute them
        for statement in sql_script.split(';'):
            if statement.strip():
                try:
                    cursor.execute(statement)
                except Exception as e:
                    print(f"Skipping or error on block: {e}")
                
    connection.commit()
    print("Database built successfully!")
    
finally:
    connection.close()
