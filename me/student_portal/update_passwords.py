import pymysql
from werkzeug.security import generate_password_hash

hash_val = generate_password_hash('admin123')

connection = pymysql.connect(host='localhost', user='root', password='root', database='student_portal')
try:
    with connection.cursor() as cursor:
        cursor.execute("UPDATE users SET password_hash = %s", (hash_val,))
    connection.commit()
    print("Passwords updated successfully!")
finally:
    connection.close()
