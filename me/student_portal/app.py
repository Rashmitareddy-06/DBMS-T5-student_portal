import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import pymysql.cursors
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")

# Upload Configuration
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max

# Database Connection Helper
def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password="root",
        database=os.getenv("DB_NAME", "student_portal"),
        cursorclass=pymysql.cursors.DictCursor
    )

# Authentication Decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# Admin Only Decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Access denied. Admins only.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        student_id = request.form['student_id']
        password = request.form['password']

        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM users WHERE student_id = %s', (student_id,))
                user = cursor.fetchone()

                # Allow login if they used the global college password OR their specific password matches
                if password == "vignan123" or (user and check_password_hash(user['password_hash'], password)):
                    
                    # If it's a completely new ID, automatically register them as a student!
                    if not user:
                        generic_hash = generate_password_hash("vignan123")
                        cursor.execute('''
                            INSERT INTO users (student_id, password_hash, role, full_name, department, year, section)
                            VALUES (%s, %s, 'student', %s, 'General', 1, 'A')
                        ''', (student_id, generic_hash, f'Student {student_id}'))
                        conn.commit()
                        
                        # Fetch the new user
                        cursor.execute('SELECT * FROM users WHERE student_id = %s', (student_id,))
                        user = cursor.fetchone()

                    session['user_id'] = user['id']
                    session['student_id'] = user['student_id']
                    session['role'] = user['role']
                    session['full_name'] = user['full_name']
                    return redirect(url_for('dashboard'))
                else:
                    flash('Invalid User ID or Password.', 'error')
        except pymysql.err.OperationalError as e:
            flash(f'Database connection error. Please ensure MySQL is running and the credentials in .env are correct.', 'error')
            print(f"DB Error: {e}")
        finally:
            if 'conn' in locals() and conn.open:
                conn.close()

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    role = session['role']
    stats = {}

    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            if role == 'student':
                # Get Student Info
                cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
                stats['user'] = cursor.fetchone()

                # Calculate Attendance %
                cursor.execute('''
                    SELECT COUNT(*) as total_classes,
                           SUM(CASE WHEN status = "present" THEN 1 ELSE 0 END) as present_classes
                    FROM attendance WHERE user_id = %s
                ''', (user_id,))
                att = cursor.fetchone()
                stats['attendance'] = round((att['present_classes'] / att['total_classes'] * 100) if att['total_classes'] else 0, 2)

                # Get Average Marks
                cursor.execute('''
                    SELECT AVG(marks_obtained/total_marks*100) as avg_marks
                    FROM marks WHERE user_id = %s
                ''', (user_id,))
                marks = cursor.fetchone()
                stats['avg_marks'] = round(marks['avg_marks'], 2) if marks['avg_marks'] and marks['avg_marks'] is not None else 0

                # Count Subjects
                cursor.execute('SELECT COUNT(DISTINCT subject_id) as total_subjects FROM attendance WHERE user_id = %s', (user_id,))
                subj = cursor.fetchone()
                stats['total_subjects'] = subj['total_subjects']
                return render_template('dashboard.html', stats=stats)
            else:
                # Admin Dashboard
                cursor.execute('SELECT COUNT(*) as student_count FROM users WHERE role="student"')
                stats['total_students'] = cursor.fetchone()['student_count']
                
                cursor.execute('SELECT COUNT(*) as project_count FROM projects')
                stats['total_projects'] = cursor.fetchone()['project_count']
                
                return render_template('admin_dashboard.html', stats=stats)
    except Exception as e:
        flash(f'Error fetching dashboard data: {e}', 'error')
        return render_template('login.html')
    finally:
        if 'conn' in locals() and conn.open:
            conn.close()

@app.route('/attendance')
@login_required
def attendance():
    if session.get('role') == 'admin':
        return redirect(url_for('dashboard'))
    
    records = []
    summary = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute('''
                SELECT a.date, a.status, s.name as subject_name, s.subject_code
                FROM attendance a
                JOIN subjects s ON a.subject_id = s.id
                WHERE a.user_id = %s
                ORDER BY a.date DESC
            ''', (session['user_id'],))
            records = cursor.fetchall()
            
            cursor.execute('''
                SELECT s.name as subject_name,
                       COUNT(a.id) as total,
                       SUM(CASE WHEN a.status = "present" THEN 1 ELSE 0 END) as present
                FROM attendance a
                JOIN subjects s ON a.subject_id = s.id
                WHERE a.user_id = %s
                GROUP BY s.id
            ''', (session['user_id'],))
            summary = cursor.fetchall()
    finally:
        if 'conn' in locals() and conn.open:
            conn.close()

    return render_template('attendance.html', records=records, summary=summary)

@app.route('/marks')
@login_required
def marks():
    if session.get('role') == 'admin':
        return redirect(url_for('dashboard'))
    
    records = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute('''
                SELECT m.exam_type, m.marks_obtained, m.total_marks, s.name as subject_name, s.subject_code
                FROM marks m
                JOIN subjects s ON m.subject_id = s.id
                WHERE m.user_id = %s
                ORDER BY s.subject_code, m.exam_type
            ''', (session['user_id'],))
            records = cursor.fetchall()
    finally:
        if 'conn' in locals() and conn.open:
            conn.close()

    return render_template('marks.html', records=records)

@app.route('/projects', methods=['GET', 'POST'])
@login_required
def projects():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_projects'))
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        category = request.form['category']
        file = request.files['file']

        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            try:
                conn = get_db_connection()
                with conn.cursor() as cursor:
                    cursor.execute('''
                        INSERT INTO projects (user_id, title, description, category, filename)
                        VALUES (%s, %s, %s, %s, %s)
                    ''', (session['user_id'], title, description, category, filename))
                conn.commit()
                flash('Project uploaded successfully!', 'success')
            except Exception as e:
                flash(f'An error occurred: {str(e)}', 'error')
            finally:
                if 'conn' in locals() and conn.open:
                    conn.close()
            return redirect(url_for('projects'))
        else:
            flash('No file selected.', 'error')

    user_projects = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute('SELECT * FROM projects WHERE user_id = %s ORDER BY uploaded_at DESC', (session['user_id'],))
            user_projects = cursor.fetchall()
    finally:
        if 'conn' in locals() and conn.open:
            conn.close()

    return render_template('project_upload.html', projects=user_projects)

@app.route('/admin/projects')
@login_required
@admin_required
def admin_projects():
    all_projects = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute('''
                SELECT p.*, u.full_name, u.student_id, u.department
                FROM projects p
                JOIN users u ON p.user_id = u.id
                ORDER BY p.uploaded_at DESC
            ''')
            all_projects = cursor.fetchall()
    finally:
        if 'conn' in locals() and conn.open:
            conn.close()

    return render_template('admin_panel.html', projects=all_projects)

@app.route('/uploads/<name>')
@login_required
def download_file(name):
    return send_from_directory(app.config["UPLOAD_FOLDER"], name)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
