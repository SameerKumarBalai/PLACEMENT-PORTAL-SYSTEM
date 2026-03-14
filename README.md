# Placement Portal Application

A comprehensive web application for managing campus recruitment and placement drives.

## Features

### Admin (Institute Placement Cell)
- Dashboard with statistics (students, companies, drives, applications)
- Approve/Reject company registrations
- Approve/Reject placement drives
- Manage students and companies
- Search functionality
- Blacklist/Deactivate accounts

### Company
- Register and create company profile
- Login after admin approval
- Create, edit, and manage placement drives
- View student applications
- Shortlist/Select/Reject students
- Update application status

### Student
- Self-registration and login
- View approved placement drives
- Apply for drives
- Track application status
- Edit profile
- Upload resume

## Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: Jinja2, HTML, CSS, Bootstrap 5
- **Database**: SQLite (programmatically created)
- **Authentication**: Werkzeug (password hashing)

## Installation & Setup

### Prerequisites
- Python 3.8 or higher

### Steps

1. **Extract the zip file**
   ```bash
   unzip placement_portal.zip
   cd placement_portal
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   Open your browser and go to: `http://localhost:5000`

## Default Admin Credentials

- **Username**: admin
- **Password**: admin123

## Database

The SQLite database (`database.db`) is created automatically when you run the application for the first time. The database includes the following tables:

- `users` - User authentication and roles
- `companies` - Company information
- `students` - Student information
- `placement_drives` - Placement drive details
- `applications` - Student applications to drives

## Project Structure

```
placement_portal/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── database.db            # SQLite database (created automatically)
├── templates/             # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Homepage
│   ├── login.html        # Login page
│   ├── admin/            # Admin templates
│   ├── company/          # Company templates
│   └── student/          # Student templates
└── static/               # Static files
    ├── css/
    │   └── style.css     # Custom CSS
    └── uploads/          # Uploaded files (resumes)

```

## Usage Guide

### For Admin
1. Login with default credentials
2. Review and approve company registrations
3. Review and approve placement drives
4. Manage students and companies
5. View overall statistics

### For Companies
1. Register as a company
2. Wait for admin approval
3. Login and create placement drives
4. Wait for drive approval
5. View applications and update status

### For Students
1. Register as a student
2. Login immediately (no approval needed)
3. Browse approved placement drives
4. Apply for drives
5. Track application status

## Key Features

- ✅ Role-based access control
- ✅ Secure password hashing
- ✅ Prevent duplicate applications
- ✅ Search functionality
- ✅ Responsive Bootstrap UI
- ✅ Complete application tracking
- ✅ Resume upload functionality
- ✅ Admin approval workflow

## Notes

- JavaScript is not used for core functionalities (as per requirements)
- Database is created programmatically (no manual creation)
- Bootstrap 5 is used for responsive UI
- All core requirements are implemented

## Support

For any issues or questions, please contact the development team.

---

**Developed as part of App Dev I Project - January 2026**