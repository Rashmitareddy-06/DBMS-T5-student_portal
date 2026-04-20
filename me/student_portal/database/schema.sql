CREATE DATABASE IF NOT EXISTS student_portal;
USE student_portal;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('student', 'admin') DEFAULT 'student',
    full_name VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL,
    year INT NOT NULL,
    section VARCHAR(10) NOT NULL
);

CREATE TABLE IF NOT EXISTS subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    subject_code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    subject_id INT NOT NULL,
    date DATE NOT NULL,
    status ENUM('present', 'absent') NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS marks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    subject_id INT NOT NULL,
    exam_type VARCHAR(50) NOT NULL,
    marks_obtained FLOAT NOT NULL,
    total_marks FLOAT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS projects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    filename VARCHAR(255) NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Insert dummy admin
INSERT IGNORE INTO users (student_id, password_hash, role, full_name, department, year, section)
VALUES ('admin', 'scrypt:32768:8:1$P9R57K1h4E1H19qE$a1fbecf044bb2adadeab1c618e7e1e69cd1032cf0dc2fb9c3272e519e34eec12e4f71a4734b423dc370830dbb1e4274ddf12d26fdf9a34bc40dbb958c89c894c', 'admin', 'System Admin', 'IT', 0, 'N/A');
-- Pass: admin123

-- Insert dummy student
INSERT IGNORE INTO users (student_id, password_hash, role, full_name, department, year, section)
VALUES ('STU001', 'scrypt:32768:8:1$P9R57K1h4E1H19qE$a1fbecf044bb2adadeab1c618e7e1e69cd1032cf0dc2fb9c3272e519e34eec12e4f71a4734b423dc370830dbb1e4274ddf12d26fdf9a34bc40dbb958c89c894c', 'student', 'John Doe', 'Computer Science', 3, 'A');
-- Pass: admin123

-- Insert some subjects
INSERT IGNORE INTO subjects (subject_code, name) VALUES ('CS301', 'Data Structures'), ('CS302', 'Web Development'), ('CS303', 'Database Management');

-- Insert some attendance for STU001
-- Assuming STU001 is id=2, subjects are 1, 2, 3
INSERT INTO attendance (user_id, subject_id, date, status) VALUES 
(2, 1, '2026-04-01', 'present'), (2, 2, '2026-04-01', 'present'), (2, 3, '2026-04-01', 'absent'),
(2, 1, '2026-04-02', 'present'), (2, 2, '2026-04-02', 'present'), (2, 3, '2026-04-02', 'present');

-- Insert some marks for STU001
INSERT INTO marks (user_id, subject_id, exam_type, marks_obtained, total_marks) VALUES
(2, 1, 'Midterm', 85, 100), (2, 2, 'Midterm', 92, 100), (2, 3, 'Midterm', 78, 100);
