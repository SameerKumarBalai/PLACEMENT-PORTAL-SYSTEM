from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Database initialization
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Users table (for authentication)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            email TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Companies table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            company_name TEXT NOT NULL,
            hr_name TEXT,
            hr_contact TEXT,
            website TEXT,
            description TEXT,
            approval_status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            student_name TEXT NOT NULL,
            student_id TEXT UNIQUE NOT NULL,
            email TEXT,
            phone TEXT,
            branch TEXT,
            cgpa REAL,
            resume_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Placement Drives table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS placement_drives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            job_title TEXT NOT NULL,
            job_description TEXT,
            eligibility_criteria TEXT,
            ctc TEXT,
            location TEXT,
            application_deadline DATE,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        )
    ''')
    
    # Applications table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            drive_id INTEGER,
            application_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Applied',
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (drive_id) REFERENCES placement_drives(id),
            UNIQUE(student_id, drive_id)
        )
    ''')
    
    # Create default admin user
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        hashed_password = generate_password_hash('admin123')
        cursor.execute("INSERT INTO users (username, password, role, email) VALUES (?, ?, ?, ?)",
                      ('admin', hashed_password, 'admin', 'admin@placement.com'))
    
    conn.commit()
    conn.close()

# Database helper function
def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first!', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Role required decorator
def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session or session['role'] != role:
                flash('Access denied!', 'error')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            if user['is_active'] == 0:
                flash('Your account has been deactivated!', 'error')
                return redirect(url_for('login'))
            
            # For company, check approval status
            if user['role'] == 'company':
                conn = get_db()
                company = conn.execute('SELECT * FROM companies WHERE user_id = ?', (user['id'],)).fetchone()
                conn.close()
                if company and company['approval_status'] != 'Approved':
                    flash('Your company registration is pending approval!', 'warning')
                    return redirect(url_for('login'))
            
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome {username}!', 'success')
            
            # Redirect based on role
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['role'] == 'company':
                return redirect(url_for('company_dashboard'))
            elif user['role'] == 'student':
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

# ==================== ADMIN ROUTES ====================
@app.route('/admin/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    conn = get_db()
    
    # Get statistics
    total_students = conn.execute('SELECT COUNT(*) as count FROM students').fetchone()['count']
    total_companies = conn.execute('SELECT COUNT(*) as count FROM companies').fetchone()['count']
    total_applications = conn.execute('SELECT COUNT(*) as count FROM applications').fetchone()['count']
    total_drives = conn.execute('SELECT COUNT(*) as count FROM placement_drives').fetchone()['count']
    
    # Pending approvals
    pending_companies = conn.execute('SELECT COUNT(*) as count FROM companies WHERE approval_status = "Pending"').fetchone()['count']
    pending_drives = conn.execute('SELECT COUNT(*) as count FROM placement_drives WHERE status = "Pending"').fetchone()['count']
    
    conn.close()
    
    return render_template('admin/dashboard.html', 
                         total_students=total_students,
                         total_companies=total_companies,
                         total_applications=total_applications,
                         total_drives=total_drives,
                         pending_companies=pending_companies,
                         pending_drives=pending_drives)

@app.route('/admin/companies')
@login_required
@role_required('admin')
def admin_companies():
    conn = get_db()
    search = request.args.get('search', '')
    
    if search:
        companies = conn.execute('''
            SELECT c.*, u.username, u.email, u.is_active 
            FROM companies c 
            JOIN users u ON c.user_id = u.id 
            WHERE c.company_name LIKE ? OR u.username LIKE ?
        ''', (f'%{search}%', f'%{search}%')).fetchall()
    else:
        companies = conn.execute('''
            SELECT c.*, u.username, u.email, u.is_active 
            FROM companies c 
            JOIN users u ON c.user_id = u.id
        ''').fetchall()
    
    conn.close()
    return render_template('admin/companies.html', companies=companies, search=search)

@app.route('/admin/company/approve/<int:company_id>')
@login_required
@role_required('admin')
def admin_approve_company(company_id):
    conn = get_db()
    conn.execute('UPDATE companies SET approval_status = "Approved" WHERE id = ?', (company_id,))
    conn.commit()
    conn.close()
    flash('Company approved successfully!', 'success')
    return redirect(url_for('admin_companies'))

@app.route('/admin/company/reject/<int:company_id>')
@login_required
@role_required('admin')
def admin_reject_company(company_id):
    conn = get_db()
    conn.execute('UPDATE companies SET approval_status = "Rejected" WHERE id = ?', (company_id,))
    conn.commit()
    conn.close()
    flash('Company rejected!', 'warning')
    return redirect(url_for('admin_companies'))

@app.route('/admin/company/toggle/<int:user_id>')
@login_required
@role_required('admin')
def admin_toggle_company(user_id):
    conn = get_db()
    user = conn.execute('SELECT is_active FROM users WHERE id = ?', (user_id,)).fetchone()
    new_status = 0 if user['is_active'] == 1 else 1
    conn.execute('UPDATE users SET is_active = ? WHERE id = ?', (new_status, user_id))
    conn.commit()
    conn.close()
    flash('Company status updated!', 'success')
    return redirect(url_for('admin_companies'))

@app.route('/admin/students')
@login_required
@role_required('admin')
def admin_students():
    conn = get_db()
    search = request.args.get('search', '')
    
    if search:
        students = conn.execute('''
            SELECT s.*, u.username, u.email, u.is_active 
            FROM students s 
            JOIN users u ON s.user_id = u.id 
            WHERE s.student_name LIKE ? OR s.student_id LIKE ? OR s.phone LIKE ?
        ''', (f'%{search}%', f'%{search}%', f'%{search}%')).fetchall()
    else:
        students = conn.execute('''
            SELECT s.*, u.username, u.email, u.is_active 
            FROM students s 
            JOIN users u ON s.user_id = u.id
        ''').fetchall()
    
    conn.close()
    return render_template('admin/students.html', students=students, search=search)

@app.route('/admin/student/toggle/<int:user_id>')
@login_required
@role_required('admin')
def admin_toggle_student(user_id):
    conn = get_db()
    user = conn.execute('SELECT is_active FROM users WHERE id = ?', (user_id,)).fetchone()
    new_status = 0 if user['is_active'] == 1 else 1
    conn.execute('UPDATE users SET is_active = ? WHERE id = ?', (new_status, user_id))
    conn.commit()
    conn.close()
    flash('Student status updated!', 'success')
    return redirect(url_for('admin_students'))

@app.route('/admin/drives')
@login_required
@role_required('admin')
def admin_drives():
    conn = get_db()
    drives = conn.execute('''
        SELECT pd.*, c.company_name 
        FROM placement_drives pd 
        JOIN companies c ON pd.company_id = c.id
    ''').fetchall()
    conn.close()
    return render_template('admin/drives.html', drives=drives)

@app.route('/admin/drive/approve/<int:drive_id>')
@login_required
@role_required('admin')
def admin_approve_drive(drive_id):
    conn = get_db()
    conn.execute('UPDATE placement_drives SET status = "Approved" WHERE id = ?', (drive_id,))
    conn.commit()
    conn.close()
    flash('Drive approved successfully!', 'success')
    return redirect(url_for('admin_drives'))

@app.route('/admin/drive/reject/<int:drive_id>')
@login_required
@role_required('admin')
def admin_reject_drive(drive_id):
    conn = get_db()
    conn.execute('UPDATE placement_drives SET status = "Rejected" WHERE id = ?', (drive_id,))
    conn.commit()
    conn.close()
    flash('Drive rejected!', 'warning')
    return redirect(url_for('admin_drives'))

# ==================== COMPANY ROUTES ====================
@app.route('/company/register', methods=['GET', 'POST'])
def company_register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        company_name = request.form['company_name']
        hr_name = request.form['hr_name']
        hr_contact = request.form['hr_contact']
        website = request.form.get('website', '')
        description = request.form.get('description', '')
        
        conn = get_db()
        
        # Check if username exists
        existing_user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if existing_user:
            flash('Username already exists!', 'error')
            conn.close()
            return redirect(url_for('company_register'))
        
        # Create user
        hashed_password = generate_password_hash(password)
        cursor = conn.execute('INSERT INTO users (username, password, role, email) VALUES (?, ?, ?, ?)',
                            (username, hashed_password, 'company', email))
        user_id = cursor.lastrowid
        
        # Create company
        conn.execute('''
            INSERT INTO companies (user_id, company_name, hr_name, hr_contact, website, description) 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, company_name, hr_name, hr_contact, website, description))
        
        conn.commit()
        conn.close()
        
        flash('Company registered successfully! Wait for admin approval.', 'success')
        return redirect(url_for('login'))
    
    return render_template('company/register.html')

@app.route('/company/dashboard')
@login_required
@role_required('company')
def company_dashboard():
    conn = get_db()
    
    # Get company details
    company = conn.execute('SELECT * FROM companies WHERE user_id = ?', (session['user_id'],)).fetchone()
    
    # Get company drives
    drives = conn.execute('''
        SELECT pd.*, 
               (SELECT COUNT(*) FROM applications WHERE drive_id = pd.id) as applicant_count
        FROM placement_drives pd 
        WHERE pd.company_id = ?
    ''', (company['id'],)).fetchall()
    
    conn.close()
    
    return render_template('company/dashboard.html', company=company, drives=drives)

@app.route('/company/drive/create', methods=['GET', 'POST'])
@login_required
@role_required('company')
def company_create_drive():
    if request.method == 'POST':
        conn = get_db()
        company = conn.execute('SELECT * FROM companies WHERE user_id = ?', (session['user_id'],)).fetchone()
        
        job_title = request.form['job_title']
        job_description = request.form['job_description']
        eligibility_criteria = request.form['eligibility_criteria']
        ctc = request.form['ctc']
        location = request.form['location']
        application_deadline = request.form['application_deadline']
        
        conn.execute('''
            INSERT INTO placement_drives 
            (company_id, job_title, job_description, eligibility_criteria, ctc, location, application_deadline) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (company['id'], job_title, job_description, eligibility_criteria, ctc, location, application_deadline))
        
        conn.commit()
        conn.close()
        
        flash('Drive created! Wait for admin approval.', 'success')
        return redirect(url_for('company_dashboard'))
    
    return render_template('company/create_drive.html')

@app.route('/company/drive/edit/<int:drive_id>', methods=['GET', 'POST'])
@login_required
@role_required('company')
def company_edit_drive(drive_id):
    conn = get_db()
    company = conn.execute('SELECT * FROM companies WHERE user_id = ?', (session['user_id'],)).fetchone()
    drive = conn.execute('SELECT * FROM placement_drives WHERE id = ? AND company_id = ?', 
                        (drive_id, company['id'])).fetchone()
    
    if not drive:
        flash('Drive not found!', 'error')
        conn.close()
        return redirect(url_for('company_dashboard'))
    
    if request.method == 'POST':
        job_title = request.form['job_title']
        job_description = request.form['job_description']
        eligibility_criteria = request.form['eligibility_criteria']
        ctc = request.form['ctc']
        location = request.form['location']
        application_deadline = request.form['application_deadline']
        
        conn.execute('''
            UPDATE placement_drives 
            SET job_title = ?, job_description = ?, eligibility_criteria = ?, 
                ctc = ?, location = ?, application_deadline = ?, status = 'Pending'
            WHERE id = ?
        ''', (job_title, job_description, eligibility_criteria, ctc, location, application_deadline, drive_id))
        
        conn.commit()
        conn.close()
        
        flash('Drive updated! Wait for admin approval.', 'success')
        return redirect(url_for('company_dashboard'))
    
    conn.close()
    return render_template('company/edit_drive.html', drive=drive)

@app.route('/company/drive/close/<int:drive_id>')
@login_required
@role_required('company')
def company_close_drive(drive_id):
    conn = get_db()
    company = conn.execute('SELECT * FROM companies WHERE user_id = ?', (session['user_id'],)).fetchone()
    conn.execute('UPDATE placement_drives SET status = "Closed" WHERE id = ? AND company_id = ?', 
                (drive_id, company['id']))
    conn.commit()
    conn.close()
    flash('Drive closed!', 'success')
    return redirect(url_for('company_dashboard'))

@app.route('/company/drive/<int:drive_id>/applications')
@login_required
@role_required('company')
def company_applications(drive_id):
    conn = get_db()
    company = conn.execute('SELECT * FROM companies WHERE user_id = ?', (session['user_id'],)).fetchone()
    drive = conn.execute('SELECT * FROM placement_drives WHERE id = ? AND company_id = ?', 
                        (drive_id, company['id'])).fetchone()
    
    if not drive:
        flash('Drive not found!', 'error')
        conn.close()
        return redirect(url_for('company_dashboard'))
    
    applications = conn.execute('''
        SELECT a.*, s.student_name, s.student_id, s.email, s.phone, s.branch, s.cgpa, s.resume_path
        FROM applications a
        JOIN students s ON a.student_id = s.id
        WHERE a.drive_id = ?
    ''', (drive_id,)).fetchall()
    
    conn.close()
    return render_template('company/applications.html', drive=drive, applications=applications)

@app.route('/company/application/status/<int:app_id>/<status>')
@login_required
@role_required('company')
def company_update_status(app_id, status):
    if status not in ['Applied', 'Shortlisted', 'Selected', 'Rejected']:
        flash('Invalid status!', 'error')
        return redirect(url_for('company_dashboard'))
    
    conn = get_db()
    conn.execute('UPDATE applications SET status = ? WHERE id = ?', (status, app_id))
    conn.commit()
    conn.close()
    
    flash(f'Application status updated to {status}!', 'success')
    return redirect(request.referrer or url_for('company_dashboard'))

# ==================== STUDENT ROUTES ====================
@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        student_name = request.form['student_name']
        student_id = request.form['student_id']
        phone = request.form['phone']
        branch = request.form['branch']
        cgpa = request.form['cgpa']
        
        conn = get_db()
        
        # Check if username or student_id exists
        existing_user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if existing_user:
            flash('Username already exists!', 'error')
            conn.close()
            return redirect(url_for('student_register'))
        
        existing_student = conn.execute('SELECT * FROM students WHERE student_id = ?', (student_id,)).fetchone()
        if existing_student:
            flash('Student ID already exists!', 'error')
            conn.close()
            return redirect(url_for('student_register'))
        
        # Create user
        hashed_password = generate_password_hash(password)
        cursor = conn.execute('INSERT INTO users (username, password, role, email) VALUES (?, ?, ?, ?)',
                            (username, hashed_password, 'student', email))
        user_id = cursor.lastrowid
        
        # Create student
        conn.execute('''
            INSERT INTO students (user_id, student_name, student_id, email, phone, branch, cgpa) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, student_name, student_id, email, phone, branch, cgpa))
        
        conn.commit()
        conn.close()
        
        flash('Registration successful! You can now login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('student/register.html')

@app.route('/student/dashboard')
@login_required
@role_required('student')
def student_dashboard():
    conn = get_db()
    
    # Get student details
    student = conn.execute('SELECT * FROM students WHERE user_id = ?', (session['user_id'],)).fetchone()
    
    # Get approved drives
    drives = conn.execute('''
        SELECT pd.*, c.company_name,
               (SELECT status FROM applications WHERE student_id = ? AND drive_id = pd.id) as application_status
        FROM placement_drives pd 
        JOIN companies c ON pd.company_id = c.id
        WHERE pd.status = 'Approved'
        ORDER BY pd.created_at DESC
    ''', (student['id'],)).fetchall()
    
    # Get applied drives
    applied_drives = conn.execute('''
        SELECT pd.*, c.company_name, a.status as application_status, a.application_date
        FROM applications a
        JOIN placement_drives pd ON a.drive_id = pd.id
        JOIN companies c ON pd.company_id = c.id
        WHERE a.student_id = ?
        ORDER BY a.application_date DESC
    ''', (student['id'],)).fetchall()
    
    conn.close()
    
    return render_template('student/dashboard.html', student=student, drives=drives, applied_drives=applied_drives)

@app.route('/student/drive/apply/<int:drive_id>')
@login_required
@role_required('student')
def student_apply_drive(drive_id):
    conn = get_db()
    student = conn.execute('SELECT * FROM students WHERE user_id = ?', (session['user_id'],)).fetchone()
    
    # Check if already applied
    existing = conn.execute('SELECT * FROM applications WHERE student_id = ? AND drive_id = ?', 
                           (student['id'], drive_id)).fetchone()
    if existing:
        flash('You have already applied to this drive!', 'warning')
        conn.close()
        return redirect(url_for('student_dashboard'))
    
    # Apply
    conn.execute('INSERT INTO applications (student_id, drive_id) VALUES (?, ?)', 
                (student['id'], drive_id))
    conn.commit()
    conn.close()
    
    flash('Application submitted successfully!', 'success')
    return redirect(url_for('student_dashboard'))

@app.route('/student/profile', methods=['GET', 'POST'])
@login_required
@role_required('student')
def student_profile():
    conn = get_db()
    student = conn.execute('SELECT * FROM students WHERE user_id = ?', (session['user_id'],)).fetchone()
    
    if request.method == 'POST':
        student_name = request.form['student_name']
        email = request.form['email']
        phone = request.form['phone']
        branch = request.form['branch']
        cgpa = request.form['cgpa']
        
        # Handle resume upload
        resume_path = student['resume_path']
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename:
                filename = secure_filename(f"{student['student_id']}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                resume_path = f"uploads/{filename}"
        
        conn.execute('''
            UPDATE students 
            SET student_name = ?, email = ?, phone = ?, branch = ?, cgpa = ?, resume_path = ?
            WHERE id = ?
        ''', (student_name, email, phone, branch, cgpa, resume_path, student['id']))
        
        conn.commit()
        conn.close()
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student_profile'))
    
    conn.close()
    return render_template('student/profile.html', student=student)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
