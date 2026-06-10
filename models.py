from datetime import datetime
from database import db

class Student(db.Model):
    __tablename__ = 'students'
    
    student_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    matric_no = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    level = db.Column(db.Integer, nullable=False)
    department = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    course_results = db.relationship('CourseResult', backref='student', lazy='dynamic')
    enrollments = db.relationship('Enrollment', backref='student', lazy='dynamic')


class Lecturer(db.Model):
    __tablename__ = 'lecturers'
    
    lecturer_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    staff_id = db.Column(db.String(50), unique=True, nullable=False)
    department = db.Column(db.String(255), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    
    courses = db.relationship('Course', backref='lecturer', lazy='dynamic')


class Course(db.Model):
    __tablename__ = 'courses'
    
    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_title = db.Column(db.String(255), nullable=False)
    credit_unit = db.Column(db.Integer, nullable=False)
    lecturer_id = db.Column(db.Integer, db.ForeignKey('lecturers.lecturer_id'), nullable=False)
    level = db.Column(db.Integer, nullable=False)
    
    enrollments = db.relationship('Enrollment', backref='course', lazy='dynamic')
    course_results = db.relationship('CourseResult', backref='course', lazy='dynamic')


class Semester(db.Model):
    __tablename__ = 'semesters'
    
    semester_id = db.Column(db.Integer, primary_key=True)
    semester_name = db.Column(db.String(255), nullable=False)
    academic_year = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=False)
    
    enrollments = db.relationship('Enrollment', backref='semester', lazy='dynamic')
    course_results = db.relationship('CourseResult', backref='semester', lazy='dynamic')


class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    
    enrollment_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.student_id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.course_id'), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey('semesters.semester_id'), nullable=False)
    
    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', 'semester_id', name='uq_enrollment'),
    )


class CourseResult(db.Model):
    __tablename__ = 'course_results'
    
    result_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.student_id'), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey('semesters.semester_id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.course_id'), nullable=False)
    assignment = db.Column(db.Float, nullable=True)
    attendance = db.Column(db.Float, nullable=True)
    mid_semester = db.Column(db.Float, nullable=True)
    quiz = db.Column(db.Float, nullable=True)
    exam_score = db.Column(db.Float, nullable=True)
    total_score = db.Column(db.Float, nullable=True)
    grade = db.Column(db.String(1), nullable=True)
    grade_point = db.Column(db.Float, nullable=True)
    
    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', 'semester_id', name='uq_course_result'),
    )


class Resource(db.Model):
    __tablename__ = 'resources'
    
    resource_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'video', 'pdf', 'article'
