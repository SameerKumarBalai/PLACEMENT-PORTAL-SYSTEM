# Placement Portal Application - Project Report

## Student Details
**Name**: [Your Name]  
**Student ID**: [Your Student ID]  
**Course**: App Dev I  
**Submission Date**: January 2026

---

## 1. Project Overview

### Problem Statement
The existing campus recruitment process is manual, inefficient, and prone to errors such as duplicate registrations and difficulty in tracking applications. A centralized web application is needed to automate and streamline the placement process for the institute, companies, and students.

### Solution Approach
Developed a comprehensive Placement Portal Application using Flask framework that provides:
- Role-based access control for Admin, Company, and Student users
- Centralized database for all placement-related data
- Automated workflows for company approval and drive management
- Real-time application tracking and status updates

---

## 2. AI/LLM Declaration

**Did you use any AI/LLM tools for this project?** [Yes/No]

**If yes, which tools?** [e.g., ChatGPT, GitHub Copilot, Emergent AI, etc.]

**How did you use them?**
- [e.g., Code suggestions and debugging]
- [e.g., Understanding Flask concepts]
- [e.g., Bootstrap UI component ideas]

**What percentage of code was AI-assisted?** [e.g., ~30%]

**Note**: All AI-generated code was reviewed, understood, and modified as per project requirements.

---

## 3. Frameworks and Libraries Used

### Backend
- **Flask 3.0.0**: Python web framework for building the application
- **Werkzeug 3.0.1**: WSGI utility library for password hashing and security

### Frontend
- **Jinja2**: Templating engine (comes with Flask)
- **HTML5**: Markup language for web pages
- **CSS3**: Styling
- **Bootstrap 5.3.0**: Responsive CSS framework

### Database
- **SQLite3**: Lightweight relational database (Python built-in)

### Additional
- **Python 3.8+**: Programming language

---

## 4. ER Diagram

```
┌─────────────┐
│    USERS    │
├─────────────┤
│ id (PK)     │
│ username    │
│ password    │
│ role        │
│ email       │
│ is_active   │
└─────────────┘
      │
      ├──────────────┬──────────────┐
      │              │              │
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  COMPANIES  │ │  STUDENTS   │ │   (ADMIN)   │
├─────────────┤ ├─────────────┤ └─────────────┘
│ id (PK)     │ │ id (PK)     │
│ user_id(FK) │ │ user_id(FK) │
│ company_name│ │ student_name│
│ hr_name     │ │ student_id  │
│ hr_contact  │ │ email       │
│ website     │ │ phone       │
│ description │ │ branch      │
│ approval_   │ │ cgpa        │
│   status    │ │ resume_path │
└─────────────┘ └─────────────┘
      │                   │
      │                   │
      ▼                   │
┌─────────────────┐       │
│ PLACEMENT_DRIVES│       │
├─────────────────┤       │
│ id (PK)         │       │
│ company_id (FK) │       │
│ job_title       │       │
│ job_description │       │
│ eligibility_    │       │
│   criteria      │       │
│ ctc             │       │
│ location        │       │
│ application_    │       │
│   deadline      │       │
│ status          │       │
└─────────────────┘       │
      │                   │
      └───────┬───────────┘
              │
              ▼
      ┌──────────────┐
      │ APPLICATIONS │
      ├──────────────┤
      │ id (PK)      │
      │ student_id   │
      │   (FK)       │
      │ drive_id (FK)│
      │ application_ │
      │   date       │
      │ status       │
      └──────────────┘

Relationships:
- Users (1) ──< (Many) Companies
- Users (1) ──< (Many) Students
- Companies (1) ──< (Many) Placement_Drives
- Students (Many) ──< (Many) Applications
- Placement_Drives (Many) ──< (Many) Applications
```

---

## 5. API Resource Endpoints (if applicable)

This application uses traditional Flask routes (not RESTful APIs). Key routes include:

### Authentication
- `GET/POST /login` - User login
- `GET /logout` - User logout

### Admin Routes
- `GET /admin/dashboard` - Admin dashboard with statistics
- `GET /admin/companies` - Manage companies
- `GET /admin/company/approve/<id>` - Approve company
- `GET /admin/company/reject/<id>` - Reject company
- `GET /admin/students` - Manage students
- `GET /admin/drives` - Manage placement drives
- `GET /admin/drive/approve/<id>` - Approve drive
- `GET /admin/drive/reject/<id>` - Reject drive

### Company Routes
- `GET/POST /company/register` - Company registration
- `GET /company/dashboard` - Company dashboard
- `GET/POST /company/drive/create` - Create placement drive
- `GET/POST /company/drive/edit/<id>` - Edit drive
- `GET /company/drive/close/<id>` - Close drive
- `GET /company/drive/<id>/applications` - View applications
- `GET /company/application/status/<id>/<status>` - Update application status

### Student Routes
- `GET/POST /student/register` - Student registration
- `GET /student/dashboard` - Student dashboard
- `GET /student/drive/apply/<id>` - Apply to drive
- `GET/POST /student/profile` - Edit profile

---

## 6. Key Features Implemented

### Core Features ✅
1. **User Management**
   - Admin, Company, and Student roles
   - Secure authentication with password hashing
   - Role-based access control

2. **Admin Functionalities**
   - Dashboard with statistics
   - Approve/Reject companies and drives
   - Search and manage students/companies
   - Blacklist accounts

3. **Company Functionalities**
   - Registration and profile creation
   - Create and manage placement drives
   - View student applications
   - Update application status (Shortlisted/Selected/Rejected)

4. **Student Functionalities**
   - Self-registration
   - Browse approved placement drives
   - Apply for drives (prevents duplicate applications)
   - Track application status
   - Edit profile and upload resume

### Additional Features
- Responsive Bootstrap UI
- Flash messages for user feedback
- Modal popups for drive details
- File upload for student resumes
- Search functionality for admin

---

## 7. Database Details

**Database Type**: SQLite  
**Creation Method**: Programmatic (via Python code in `app.py`)  
**Database File**: `database.db` (created automatically on first run)

**Tables**:
1. `users` - User authentication
2. `companies` - Company information
3. `students` - Student information
4. `placement_drives` - Drive details
5. `applications` - Student applications

---

## 8. Challenges Faced and Solutions

1. **Challenge**: Preventing duplicate applications
   - **Solution**: Added UNIQUE constraint on (student_id, drive_id) in applications table

2. **Challenge**: Company login before approval
   - **Solution**: Added approval status check in login route

3. **Challenge**: Role-based access control
   - **Solution**: Created custom decorators for login_required and role_required

---

## 9. Testing

The application was tested for:
- ✅ User registration (Company and Student)
- ✅ User login with different roles
- ✅ Admin approval workflows
- ✅ Drive creation and management
- ✅ Application submission and tracking
- ✅ Profile editing and resume upload
- ✅ Search functionality
- ✅ Responsive UI on different screen sizes

---

## 10. Conclusion

The Placement Portal Application successfully addresses the problem of manual campus recruitment processes by providing a centralized, automated platform. All core requirements have been implemented using Flask, Jinja2, Bootstrap, and SQLite as specified in the project statement.

---

## 11. Video Presentation Link

**YouTube/Drive Link**: [Your Video Link Here]

**Video Duration**: 5-10 minutes  
**Video Contents**:
- Short introduction
- Project approach and architecture
- Key features demonstration
- Additional features (if any)

---

## 12. How to Run

1. Extract the zip file
2. Install dependencies: `pip install -r requirements.txt`
3. Run the application: `python app.py`
4. Access at: `http://localhost:5000`
5. Login as admin with username: `admin`, password: `admin123`

---

**Submitted by**: [Your Name]  
**Date**: [Submission Date]
