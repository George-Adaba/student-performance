-- SQL script to create all tables for Student Performance Analysis System
-- Run this in the Supabase SQL Editor once

CREATE TABLE IF NOT EXISTS students (
    student_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    matric_no VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    level INTEGER NOT NULL,
    department VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS lecturers (
    lecturer_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    staff_id VARCHAR(20) UNIQUE NOT NULL,
    department VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
    course_id SERIAL PRIMARY KEY,
    course_code VARCHAR(20) UNIQUE NOT NULL,
    course_title VARCHAR(150) NOT NULL,
    credit_unit INTEGER NOT NULL,
    lecturer_id INTEGER REFERENCES lecturers(lecturer_id),
    level INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS semesters (
    semester_id SERIAL PRIMARY KEY,
    semester_name VARCHAR(50) NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    is_active BOOLEAN DEFAULT FALSE,
    UNIQUE(semester_name, academic_year)
);

CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(student_id),
    course_id INTEGER REFERENCES courses(course_id),
    semester_id INTEGER REFERENCES semesters(semester_id),
    UNIQUE(student_id, course_id, semester_id)
);

CREATE TABLE IF NOT EXISTS course_results (
    result_id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(student_id),
    semester_id INTEGER REFERENCES semesters(semester_id),
    course_id INTEGER REFERENCES courses(course_id),
    assignment FLOAT DEFAULT 0,
    attendance FLOAT DEFAULT 0,
    mid_semester FLOAT DEFAULT 0,
    quiz FLOAT DEFAULT 0,
    exam_score FLOAT DEFAULT 0,
    total_score FLOAT,
    grade VARCHAR(2),
    grade_point FLOAT,
    UNIQUE(student_id, course_id, semester_id)
);

CREATE TABLE IF NOT EXISTS resources (
    resource_id SERIAL PRIMARY KEY,
    course_code VARCHAR(20) NOT NULL,
    title VARCHAR(200) NOT NULL,
    url VARCHAR(500) NOT NULL,
    type VARCHAR(20) NOT NULL
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_students_email ON students(email);
CREATE INDEX IF NOT EXISTS idx_lecturers_email ON lecturers(email);
CREATE INDEX IF NOT EXISTS idx_courses_lecturer_id ON courses(lecturer_id);
CREATE INDEX IF NOT EXISTS idx_course_results_student_id ON course_results(student_id);
CREATE INDEX IF NOT EXISTS idx_course_results_semester_id ON course_results(semester_id);
CREATE INDEX IF NOT EXISTS idx_course_results_course_id ON course_results(course_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_student_id ON enrollments(student_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_course_id ON enrollments(course_id);
CREATE INDEX IF NOT EXISTS idx_enrollments_semester_id ON enrollments(semester_id);
