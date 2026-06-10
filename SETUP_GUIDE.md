# ResultIQ - Student Performance Analysis System

## SETUP GUIDE

This is a complete Student Performance Analysis System built with Flask, Supabase (PostgreSQL via REST API), and Chart.js. Follow the steps below to get it running.

---

## PREREQUISITES

- **Python 3.8+** installed on your system
- **Supabase Account** (free tier available at https://supabase.com)
- **pip** (Python package manager)

---

## STEP 1: Clone/Setup Project

Ensure you're in the project directory:
```bash
cd "c:\Users\GEORGE\Desktop\student performance"
```

---

## STEP 2: Create Virtual Environment

Create and activate a Python virtual environment:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

---

## STEP 3: Create Supabase Project

1. **Sign up/Log in to Supabase:**
   - Go to https://supabase.com
   - Click "Start your project" and sign in

2. **Create a new project:**
   - Click "New Project"
   - Enter project name (e.g., "student-performance")
   - Set a strong database password
   - Choose your region (closest to you)
   - Click "Create new project"

3. **Wait for project creation** (takes 1-2 minutes)

---

## STEP 4: Create Database Tables

1. **Go to SQL Editor in your Supabase project:**
   - Click "SQL Editor" in the left sidebar
   - Click "New Query"

2. **Copy and paste the entire contents of `setup_tables.sql`:**
   - Open [setup_tables.sql](setup_tables.sql) in your editor
   - Copy all the SQL code
   - Paste into the Supabase SQL Editor
   - Click "Run" (or press Ctrl+Enter)

3. **Verify tables were created:**
   - Navigate to "Database" → "Tables" in Supabase
   - You should see 7 tables: students, lecturers, courses, semesters, enrollments, course_results, resources

---

## STEP 5: Configure Environment Variables

1. **Copy `.env.example` to `.env`:**
   ```bash
   copy .env.example .env
   ```

2. **Get your Supabase credentials:**
   - In Supabase Dashboard, click **Settings → API**
   - Copy the **Project URL** (looks like: `https://db.xxxxx.supabase.co`)
   - Copy the **anon public** key (the long token under "anon public")

3. **Edit `.env` with your credentials:**
   ```
   SUPABASE_URL=https://db.xxxxx.supabase.co
   SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   JWT_SECRET_KEY=your-long-random-secret-key-here
   ```

4. **Generate a secure JWT secret key:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
   Copy the output and paste it as `JWT_SECRET_KEY` in `.env`

---

## STEP 6: Install Dependencies

Install all required Python packages:
```bash
pip install -r requirements.txt
```

---

## STEP 7: Seed Sample Data

Populate the database with sample data:
```bash
python seed.py
```

This creates:
- 2 Lecturers
- 5 Students  
- 6 Courses
- 2 Semesters
- Enrollments and Results
- 12 Learning Resources

**Test Credentials:**

**Student Login:**
- Email: `uche.okafor@student.edu`
- Password: `student123`

**Lecturer Login:**
- Email: `chioma.okonkwo@university.edu`
- Password: `lecturer123`

---

## STEP 8: Run the Application

Start the Flask development server:
```bash
python app.py
```

Or using Flask CLI:
```bash
flask run
```

The application will be available at:
```
http://localhost:5000
```

---

## ACCESSING THE APPLICATION

1. **Home Page:** http://localhost:5000/
2. **Login Page:** http://localhost:5000/auth/login
3. **Student Dashboard:** http://localhost:5000/student/dashboard (after login)
4. **Lecturer Dashboard:** http://localhost:5000/lecturer/dashboard (after login)

---

## FEATURES

### For Students
- **Dashboard:** View GPA, CGPA, carry-over risk alerts
- **Results:** View semester results with grade breakdown
- **GPA Trends:** Visual charts showing GPA progression
- **Learning Resources:** Recommended resources for courses with low grades
- **Radar Charts:** Score breakdown visualization

### For Lecturers
- **Dashboard:** View course statistics, class averages
- **Score Management:** Enter and edit student scores with live grade calculation
- **CSV Upload/Download:** Bulk import/export student scores
- **Class Performance:** Track average scores per course
- **Reports:** View course statistics

### Core Features
- **JWT Authentication:** Secure login with role-based access
- **Responsive Design:** Works on desktop, tablet, and mobile
- **Professional UI:** Modern blue theme with smooth interactions
- **Real-time Grade Calculation:** Instant feedback as scores are entered
- **Data Export:** Download course templates and results as CSV
- **REST API:** All database access through Supabase REST API (no direct DB connections)

---

## PROJECT STRUCTURE

```
student performance/
├── app.py                      # Application factory
├── config.py                   # Configuration & environment
├── supabase_client.py          # Supabase client initialization
├── seed.py                     # Sample data script
│
├── routes/
│   ├── __init__.py
│   ├── auth.py                 # Authentication routes
│   ├── student.py              # Student routes
│   └── lecturer.py             # Lecturer routes
│
├── logic/
│   ├── __init__.py
│   ├── grades.py               # Grade calculation logic
│   └── intelligence.py         # At-risk detection & recommendations
│
├── templates/
│   ├── base.html               # Base layout (sidebar, topbar)
│   ├── home.html               # Landing page
│   ├── auth/
│   │   └── login.html          # Login page
│   ├── student/
│   │   ├── dashboard.html
│   │   └── results.html
│   └── lecturer/
│       ├── dashboard.html
│       └── scores.html
│
├── static/
│   ├── css/
│   │   └── style.css           # Main stylesheet (blue theme)
│   └── js/
│       ├── charts.js           # Chart.js initialization
│       └── login.js            # Login flow logic
│
├── setup_tables.sql            # SQL DDL for table creation
├── .env.example                # Environment template
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## DATABASE SCHEMA

The system uses 7 main tables in Supabase:

1. **students** - Student accounts and info
2. **lecturers** - Lecturer accounts and info
3. **courses** - Course definitions
4. **semesters** - Academic semesters
5. **enrollments** - Student-Course-Semester registration
6. **course_results** - Individual student scores and grades
7. **resources** - Learning resources for course recommendations

All queries use the Supabase REST API via the supabase-py client. No direct PostgreSQL connections are used.

---

## SECURITY NOTES

- **Passwords:** All passwords are hashed with bcrypt
- **Authentication:** JWT tokens stored in httpOnly cookies
- **API Access:** Supabase API key requires proper RLS policies (configure in Supabase as needed)
- **Session Timeout:** 2 hours (or 30 days with "Remember Me")
- **Role-Based Access:** All routes check user role

---

## TROUBLESHOOTING

### "ModuleNotFoundError: No module named 'supabase'"
**Solution:** Ensure you're in the virtual environment and run:
```bash
pip install -r requirements.txt
```

### "Error: SUPABASE_URL or SUPABASE_KEY not set"
**Solution:**
- Verify `.env` file exists in project root
- Check `SUPABASE_URL` and `SUPABASE_KEY` are present and non-empty
- Make sure you copied the values from Supabase Settings → API correctly

### "Error connecting to Supabase"
**Solution:**
- Verify your Supabase project is running (check dashboard status)
- Confirm `SUPABASE_URL` and `SUPABASE_KEY` match your project
- Check your internet connection
- Try accessing Supabase dashboard directly to verify account/project access

### "Tables not found in database"
**Solution:**
- Run the SQL from `setup_tables.sql` in Supabase SQL Editor
- Verify tables exist by checking Database → Tables in Supabase
- Ensure you're using the correct Supabase project

### "No results showing on dashboard"
**Solution:** Run the seed script:
```bash
python seed.py
```

### Port 5000 already in use
**Solution:** Run on a different port:
```bash
flask run --port 5001
```

### Login not working
**Solution:**
- Check credentials match the seed data
- Verify database was seeded with `python seed.py`
- Check `.env` `JWT_SECRET_KEY` is set
- Verify Supabase is accessible

---

## PRODUCTION DEPLOYMENT

For production deployment:

1. **Set `debug=False`** in `app.py`
2. **Use a production WSGI server** like Gunicorn:
   ```bash
   pip install gunicorn
   gunicorn --bind 0.0.0.0:5000 app:create_app()
   ```
3. **Use HTTPS** (SSL certificates)
4. **Enable CORS** if needed for cross-origin requests
5. **Set strong `JWT_SECRET_KEY`**
6. **Use environment variables** for all sensitive data
7. **Configure Supabase Row Level Security (RLS)** for data access control
8. **Enable database backups** in Supabase Project Settings

---

## SUPPORT & DOCUMENTATION

- **Flask:** https://flask.palletsprojects.com/
- **Supabase:** https://supabase.com/docs
- **Supabase Python Client:** https://github.com/supabase-community/supabase-py
- **Chart.js:** https://www.chartjs.org/

---

## LICENSE

This project is provided as-is for educational purposes.

---

## Getting Help

If you encounter issues:
1. Check the error message carefully
2. Review the troubleshooting section above
3. Verify all environment variables are set correctly
4. Ensure Supabase project is running and accessible
5. Check that all dependencies are installed with correct versions
6. Verify database tables exist in Supabase

---

**Enjoy using ResultIQ!** 🎓📊






Ageorge1200?909
