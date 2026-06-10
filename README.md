# ResultIQ - Student Performance Analysis System

> A comprehensive web application for tracking and analyzing student academic performance with role-based dashboards for students and lecturers.

## 🎯 Overview

ResultIQ is a full-stack student performance management system built with Flask, PostgreSQL, and Chart.js. It provides:

- **Student Portal:** View grades, GPA trends, carry-over risk alerts, and learning resources
- **Lecturer Portal:** Manage scores, track class performance, and generate reports
- **Intelligent Features:** At-risk detection and personalized learning resource recommendations
- **Professional UI:** Modern blue-themed dashboard with responsive design

## ✨ Features

### For Students
- 📊 Dashboard with GPA, CGPA, and carry-over risk alerts
- 📈 Visual GPA trend and course performance charts
- 📋 Detailed semester results with grade breakdown
- 🎓 Learning resource recommendations for low grades
- 📱 Responsive mobile-friendly interface

### For Lecturers
- 📊 Dashboard with class statistics and averages
- ✏️ Score entry with real-time grade calculation
- 📥 CSV bulk import/export for scores
- 📈 Class performance charts and analytics
- 🔐 Secure role-based access control

### Core System
- 🔐 JWT authentication with role-based access
- 🎨 Professional blue-themed UI with Tailwind-like styling
- 📱 Mobile-responsive layout
- 📊 Chart.js data visualization
- ⚡ Real-time calculations and live updates
- 🛡️ Secure password hashing with bcrypt

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Backend** | Python 3.8+, Flask 3.0.3 |
| **Database** | PostgreSQL, SQLAlchemy ORM |
| **Authentication** | JWT with httpOnly Cookies |
| **Charts** | Chart.js |
| **Styling** | Custom CSS with blue theme |

## 📋 Database Schema

```
students
├── student_id (PK)
├── name, email, matric_no
├── password_hash
├── level, department
└── created_at

lecturers
├── lecturer_id (PK)
├── name, email, staff_id
├── password_hash
└── department

courses
├── course_id (PK)
├── course_code, course_title
├── credit_unit, level
└── lecturer_id (FK)

semesters
├── semester_id (PK)
├── semester_name, academic_year
└── is_active

enrollments
├── enrollment_id (PK)
├── student_id (FK)
├── course_id (FK)
└── semester_id (FK)

course_results
├── result_id (PK)
├── student_id, course_id, semester_id (FK)
├── assignment, attendance, mid_semester, quiz, exam_score
├── total_score, grade, grade_point (computed)
└── created_at

resources
├── resource_id (PK)
├── course_code
├── title, url, type
└── (for learning recommendations)
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL
- pip

### Installation

1. **Clone/enter project directory:**
   ```bash
   cd "path/to/student performance"
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   copy .env.example .env
   # Edit .env with your DATABASE_URL and JWT_SECRET_KEY
   ```

5. **Initialize database:**
   ```bash
   python seed.py
   ```

6. **Run the server:**
   ```bash
   python app.py
   ```

7. **Access the application:**
   - Home: http://localhost:5000
   - Login: http://localhost:5000/auth/login

### Test Credentials

**Student:**
- Email: `uche.okafor@student.edu`
- Password: `student123`

**Lecturer:**
- Email: `chioma.okonkwo@university.edu`
- Password: `lecturer123`

## 📁 Project Structure

```
student_performance/
├── app.py                          # Application factory
├── config.py                       # Configuration & env variables
├── database.py                     # SQLAlchemy instance
├── models.py                       # SQLAlchemy ORM models
├── seed.py                         # Sample data generator
│
├── routes/                         # Flask blueprints
│   ├── auth.py                     # Authentication & JWT
│   ├── student.py                  # Student dashboard routes
│   └── lecturer.py                 # Lecturer dashboard routes
│
├── logic/                          # Business logic
│   ├── grades.py                   # Grade calculation & GPA
│   └── intelligence.py             # Risk detection & recommendations
│
├── templates/                      # Jinja2 templates
│   ├── base.html                   # Base layout
│   ├── home.html                   # Landing page
│   ├── auth/login.html
│   ├── student/dashboard.html
│   ├── student/results.html
│   ├── lecturer/dashboard.html
│   └── lecturer/scores.html
│
├── static/
│   ├── css/style.css               # Main stylesheet
│   └── js/
│       ├── charts.js               # Chart initialization
│       └── login.js                # Login flow logic
│
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment template
└── SETUP_GUIDE.md                  # Detailed setup instructions
```

## 📊 Grade Calculation

**Score Components:**
- Assignment: Max 10 points (10% weight)
- Attendance: Max 5 points (5% weight)
- Mid-Semester: Max 15 points (15% weight)
- Quiz: Max 10 points (10% weight)
- Exam: Max 60 points (60% weight)
- **Total: 100 points**

**Grade Scale:**
| Total Score | Grade | Points |
|---|---|---|
| 70-100 | A | 5.0 |
| 60-69 | B | 4.0 |
| 50-59 | C | 3.0 |
| 45-49 | D | 2.0 |
| 40-44 | E | 1.0 |
| 0-39 | F | 0.0 |

**GPA:** Semester average weighted by credit units
**CGPA:** Cumulative GPA across all semesters (computed at query time, never stored)

## 🔐 Security Features

- ✅ Passwords hashed with bcrypt
- ✅ JWT tokens in httpOnly cookies
- ✅ Role-based access control
- ✅ Automatic token refresh within 24 hours of expiry
- ✅ 2-hour session timeout (or 30 days with "Remember Me")
- ✅ SQL injection protection via SQLAlchemy ORM
- ✅ CSRF protection ready

## 📱 Responsive Design

The application is fully responsive with breakpoints at:
- **Desktop:** Full sidebar navigation
- **Tablet (768px):** Collapsible sidebar
- **Mobile (480px):** Hamburger menu with overlay

## 🎨 Design System

**Color Palette:**
- Primary: `#185FA5` (Professional Blue)
- Dark: `#0C447C` (Navy)
- Light: `#E6F1FB` (Sky Blue)
- Success: `#198754` (Green)
- Danger: `#dc3545` (Red)
- Warning: `#ffc107` (Amber)

**Components:**
- Stat cards with icons
- Data tables with sorting
- Line & radar charts
- Grade badges (color-coded)
- Toast notifications
- Form inputs with validation

## 📈 Key Calculations

### At-Risk Detection
A course is flagged as "at-risk" if:
- Total score < 45, OR
- Exam score < 35

### Carry-Over Alerts
Students see alerts on dashboard if they have any at-risk courses in the current semester.

### Resource Recommendations
When a student has grade D, E, or F in a course, up to 3 learning resources for that course are automatically recommended.

## 🔄 API Endpoints

### Authentication
- `GET /auth/login` - Login page
- `POST /auth/login` - Authenticate user
- `GET /auth/detect-role` - Detect user role by email
- `GET /auth/logout` - Logout

### Student Routes
- `GET /student/dashboard` - Student dashboard
- `GET /student/results` - Semester results

### Lecturer Routes
- `GET /lecturer/dashboard` - Lecturer dashboard
- `GET /lecturer/scores` - Score management page
- `POST /lecturer/scores` - Save scores
- `GET /lecturer/scores/template` - Download CSV template
- `POST /lecturer/upload-csv` - Bulk upload scores

## 🚀 Deployment

### Local Development
```bash
python app.py
```

### Production (Gunicorn)
```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 app:create_app()
```

### Environment Variables (Production)
```env
DATABASE_URL=postgresql://user:password@host:port/db
JWT_SECRET_KEY=your-long-secure-random-key
FLASK_ENV=production
```

## 📚 Learning Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Chart.js Guide](https://www.chartjs.org/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
- [JWT Authentication](https://jwt.io/)

## 🐛 Troubleshooting

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed troubleshooting steps.

**Quick Fixes:**
- Missing modules: `pip install -r requirements.txt`
- Database errors: Check `DATABASE_URL` in `.env`
- No data: Run `python seed.py`
- Port in use: `flask run --port 5001`

## 📝 License

This project is provided for educational purposes.

## 👨‍💼 About

ResultIQ is a complete student performance management system demonstrating:
- Full-stack web application architecture
- Secure authentication and authorization
- Complex data relationships and calculations
- Responsive UI/UX design
- Database design best practices
- Professional code organization

---

**Built with ❤️ for academic institutions**
