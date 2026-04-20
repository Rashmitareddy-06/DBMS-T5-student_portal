import os
import pymysql.cursors
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash
import random
from datetime import datetime, timedelta

load_dotenv()

def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password="root",
        database=os.getenv("DB_NAME", "student_portal"),
        cursorclass=pymysql.cursors.DictCursor
    )

def seed():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # 1. Add Subjects
            subjects = [
                ("Data Structures", "CS201"),
                ("Database Management", "CS202"),
                ("Operating Systems", "CS203"),
                ("Computer Networks", "CS204")
            ]
            for name, code in subjects:
                # Assuming subject_code is unique, we insert or ignore
                try:
                    cursor.execute('INSERT INTO subjects (name, subject_code) VALUES (%s, %s)', (name, code))
                except pymysql.err.IntegrityError:
                    pass # Already exists
            
            # Fetch subject IDs
            cursor.execute('SELECT id FROM subjects')
            subject_ids = [row['id'] for row in cursor.fetchall()]

            # 2. Add 5 Students
            students_data = [
                ("24891A6776", "Rahul Sharma", "CSE", 1, "A"),
                ("24891A6777", "Priya Singh", "CSE", 1, "A"),
                ("24891A6778", "Amit Kumar", "CSE", 1, "B"),
                ("24891A6779", "Neha Reddy", "IT", 1, "A"),
                ("24891A6780", "Sandeep Verma", "ECE", 1, "C")
            ]
            
            user_ids = []
            generic_hash = generate_password_hash("vignan123")
            for sid, name, dept, year, sec in students_data:
                cursor.execute('SELECT id FROM users WHERE student_id = %s', (sid,))
                existing = cursor.fetchone()
                if not existing:
                    cursor.execute('''
                        INSERT INTO users (student_id, password_hash, role, full_name, department, year, section)
                        VALUES (%s, %s, 'student', %s, %s, %s, %s)
                    ''', (sid, generic_hash, name, dept, year, sec))
                    user_ids.append(cursor.lastrowid)
                else:
                    user_ids.append(existing['id'])

            # Clear existing attendance/marks for these users so we can re-run the script safely
            if user_ids:
                format_strings = ','.join(['%s'] * len(user_ids))
                cursor.execute(f'DELETE FROM attendance WHERE user_id IN ({format_strings})', tuple(user_ids))
                cursor.execute(f'DELETE FROM marks WHERE user_id IN ({format_strings})', tuple(user_ids))

            # 3. Add Attendance (Last 10 days for each subject)
            dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(10)]
            for uid in user_ids:
                for sub_id in subject_ids:
                    for date in dates:
                        # 80% chance of being present
                        status = random.choices(["present", "absent"], weights=[80, 20])[0]
                        cursor.execute('''
                            INSERT INTO attendance (user_id, subject_id, date, status)
                            VALUES (%s, %s, %s, %s)
                        ''', (uid, sub_id, date, status))

            # 4. Add Marks
            exam_types = ["Mid 1", "Mid 2", "Final"]
            for uid in user_ids:
                for sub_id in subject_ids:
                    for exam in exam_types:
                        total = 100 if exam == "Final" else 50
                        # Random marks between 40% and 100%
                        obtained = random.randint(int(total*0.4), total)
                        cursor.execute('''
                            INSERT INTO marks (user_id, subject_id, exam_type, marks_obtained, total_marks)
                            VALUES (%s, %s, %s, %s, %s)
                        ''', (uid, sub_id, exam, obtained, total))

        conn.commit()
        print("Successfully seeded 5 students with subjects, attendance, and marks!")

    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    seed()
