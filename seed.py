"""
Seed script to populate the database with sample data.
Idempotent - safe to run multiple times.
"""
import sys
from supabase_client import supabase
from routes.auth import hash_password
from logic.grades import compute_and_store_result


def seed_database():
    """Populate database with sample data."""
    try:
        # Check if data already exists
        students_response = supabase.table('students').select('*').limit(1).execute()
        lecturers_response = supabase.table('lecturers').select('*').limit(1).execute()
        
        if (students_response.data and len(students_response.data) > 0) or \
           (lecturers_response.data and len(lecturers_response.data) > 0):
            print("Database already seeded. Skipping...")
            return
        
        print("Seeding database...")
        
        # Create Lecturers
        lecturers = [
            {
                'name': 'Dr. Chioma Okonkwo',
                'email': 'chioma.okonkwo@university.edu',
                'staff_id': 'L001',
                'department': 'Computer Science',
                'password_hash': hash_password('lecturer123')
            },
            {
                'name': 'Prof. Adeyemi Balogun',
                'email': 'adeyemi.balogun@university.edu',
                'staff_id': 'L002',
                'department': 'Mathematics',
                'password_hash': hash_password('lecturer456')
            },
        ]
        
        for lecturer in lecturers:
            supabase.table('lecturers').upsert(
                lecturer,
                on_conflict='email'
            ).execute()
        
        print("✓ Created 2 lecturers")
        
        # Get lecturer IDs for course assignment
        lecturers_response = supabase.table('lecturers').select('*').execute()
        lecturer_map = {lec['email']: lec for lec in lecturers_response.data}
        lecturer1_id = lecturer_map['chioma.okonkwo@university.edu']['lecturer_id']
        lecturer2_id = lecturer_map['adeyemi.balogun@university.edu']['lecturer_id']
        
        # Create Students
        students = [
            {
                'name': 'Uche Okafor',
                'email': 'uche.okafor@student.edu',
                'matric_no': 'STU001',
                'password_hash': hash_password('student123'),
                'level': 200,
                'department': 'Computer Science'
            },
            {
                'name': 'Amara Ejiofor',
                'email': 'amara.ejiofor@student.edu',
                'matric_no': 'STU002',
                'password_hash': hash_password('student123'),
                'level': 200,
                'department': 'Computer Science'
            },
            {
                'name': 'Segun Adeleke',
                'email': 'segun.adeleke@student.edu',
                'matric_no': 'STU003',
                'password_hash': hash_password('student123'),
                'level': 300,
                'department': 'Mathematics'
            },
            {
                'name': 'Zainab Muhammad',
                'email': 'zainab.muhammad@student.edu',
                'matric_no': 'STU004',
                'password_hash': hash_password('student123'),
                'level': 200,
                'department': 'Computer Science'
            },
            {
                'name': 'Chukwu Nwabudike',
                'email': 'chukwu.nwabudike@student.edu',
                'matric_no': 'STU005',
                'password_hash': hash_password('student123'),
                'level': 300,
                'department': 'Mathematics'
            },
        ]
        
        for student in students:
            supabase.table('students').upsert(
                student,
                on_conflict='email'
            ).execute()
        
        print("✓ Created 5 students")
        
        # Get student IDs
        students_response = supabase.table('students').select('*').execute()
        student_map = {s['email']: s for s in students_response.data}
        
        # Create Courses
        courses = [
            {
                'course_code': 'CS101',
                'course_title': 'Introduction to Programming',
                'credit_unit': 3,
                'lecturer_id': lecturer1_id,
                'level': 200
            },
            {
                'course_code': 'CS201',
                'course_title': 'Data Structures',
                'credit_unit': 4,
                'lecturer_id': lecturer1_id,
                'level': 200
            },
            {
                'course_code': 'CS301',
                'course_title': 'Database Systems',
                'credit_unit': 4,
                'lecturer_id': lecturer1_id,
                'level': 300
            },
            {
                'course_code': 'MATH101',
                'course_title': 'Calculus I',
                'credit_unit': 3,
                'lecturer_id': lecturer2_id,
                'level': 200
            },
            {
                'course_code': 'MATH201',
                'course_title': 'Linear Algebra',
                'credit_unit': 4,
                'lecturer_id': lecturer2_id,
                'level': 200
            },
            {
                'course_code': 'MATH301',
                'course_title': 'Real Analysis',
                'credit_unit': 4,
                'lecturer_id': lecturer2_id,
                'level': 300
            },
        ]
        
        for course in courses:
            supabase.table('courses').upsert(
                course,
                on_conflict='course_code'
            ).execute()
        
        print("✓ Created 6 courses")
        
        # Get course IDs
        courses_response = supabase.table('courses').select('*').execute()
        course_map = {c['course_code']: c for c in courses_response.data}
        
        # Create Semesters
        semesters = [
            {
                'semester_name': 'First Semester',
                'academic_year': '2023/2024',
                'is_active': True
            },
            {
                'semester_name': 'Second Semester',
                'academic_year': '2022/2023',
                'is_active': False
            },
        ]
        
        for semester in semesters:
            supabase.table('semesters').upsert(
                semester,
                on_conflict='semester_name,academic_year'
            ).execute()
        
        print("✓ Created 2 semesters")
        
        # Get semester IDs
        semesters_response = supabase.table('semesters').select('*').execute()
        semester_map = {(s['semester_name'], s['academic_year']): s for s in semesters_response.data}
        
        # Create Enrollments
        level_200_course_codes = ['CS101', 'CS201', 'MATH101', 'MATH201']
        level_300_course_codes = ['CS301', 'MATH301']
        level_200_students = [s for s in students if s['level'] == 200]
        level_300_students = [s for s in students if s['level'] == 300]
        
        enrollment_count = 0
        
        for student in level_200_students:
            student_id = student_map[student['email']]['student_id']
            for course_code in level_200_course_codes:
                course_id = course_map[course_code]['course_id']
                for semester in semesters:
                    semester_id = semester_map[(semester['semester_name'], semester['academic_year'])]['semester_id']
                    
                    supabase.table('enrollments').upsert({
                        'student_id': student_id,
                        'course_id': course_id,
                        'semester_id': semester_id,
                    }, on_conflict='student_id,course_id,semester_id').execute()
                    enrollment_count += 1
        
        for student in level_300_students:
            student_id = student_map[student['email']]['student_id']
            for course_code in level_300_course_codes:
                course_id = course_map[course_code]['course_id']
                for semester in semesters:
                    semester_id = semester_map[(semester['semester_name'], semester['academic_year'])]['semester_id']
                    
                    supabase.table('enrollments').upsert({
                        'student_id': student_id,
                        'course_id': course_id,
                        'semester_id': semester_id,
                    }, on_conflict='student_id,course_id,semester_id').execute()
                    enrollment_count += 1
        
        print("✓ Created enrollments")
        
        # Create Course Results with varied scores
        result_scores = [
            {'assignment': 10, 'attendance': 5, 'mid_semester': 15, 'quiz': 10, 'exam_score': 58},  # A
            {'assignment': 9, 'attendance': 4.5, 'mid_semester': 14, 'quiz': 9, 'exam_score': 55},  # A
            {'assignment': 7, 'attendance': 4, 'mid_semester': 10, 'quiz': 7, 'exam_score': 42},   # A
            {'assignment': 5, 'attendance': 2, 'mid_semester': 8, 'quiz': 5, 'exam_score': 20},    # E
            {'assignment': 6, 'attendance': 3, 'mid_semester': 9, 'quiz': 6, 'exam_score': 15},    # F
            {'assignment': 6, 'attendance': 3, 'mid_semester': 8, 'quiz': 6, 'exam_score': 25},    # D
        ]
        
        # Get all enrollments and create results
        all_enrollments_response = supabase.table('enrollments').select('*').execute()
        all_enrollments = all_enrollments_response.data if all_enrollments_response.data else []
        
        for idx, enrollment in enumerate(all_enrollments):
            score_template = result_scores[idx % len(result_scores)]
            
            result_dict = {
                'student_id': enrollment['student_id'],
                'course_id': enrollment['course_id'],
                'semester_id': enrollment['semester_id'],
                'assignment': score_template['assignment'],
                'attendance': score_template['attendance'],
                'mid_semester': score_template['mid_semester'],
                'quiz': score_template['quiz'],
                'exam_score': score_template['exam_score'],
            }
            
            # Compute derived fields
            result_dict = compute_and_store_result(result_dict)
            
            supabase.table('course_results').upsert(
                result_dict,
                on_conflict='student_id,course_id,semester_id'
            ).execute()
        
        print("✓ Created course results")
        
        # Create Resources
        resources = [
            {'course_code': 'CS101', 'title': 'Python Programming Basics - Full Course', 'url': 'https://www.youtube.com/watch?v=_uQrJ0TkSuc', 'type': 'video'},
            {'course_code': 'CS101', 'title': 'Introduction to Programming - PDF Guide', 'url': 'https://example.com/cs101-guide.pdf', 'type': 'pdf'},
            {'course_code': 'CS201', 'title': 'Data Structures Tutorial Series', 'url': 'https://www.youtube.com/watch?v=ZHyQKF5T4nA', 'type': 'video'},
            {'course_code': 'CS201', 'title': 'Stack and Queue Implementation', 'url': 'https://example.com/data-structures-article', 'type': 'article'},
            {'course_code': 'CS301', 'title': 'Database Design Course', 'url': 'https://www.youtube.com/watch?v=4Z9KEBexzcM', 'type': 'video'},
            {'course_code': 'CS301', 'title': 'SQL Advanced Techniques', 'url': 'https://example.com/advanced-sql.pdf', 'type': 'pdf'},
            {'course_code': 'MATH101', 'title': 'Calculus Fundamentals - Khan Academy', 'url': 'https://www.youtube.com/watch?v=ISfO_-ZqAo0', 'type': 'video'},
            {'course_code': 'MATH101', 'title': 'Calculus Textbook - Chapter 1-3', 'url': 'https://example.com/calculus-textbook.pdf', 'type': 'pdf'},
            {'course_code': 'MATH201', 'title': 'Linear Algebra Complete Course', 'url': 'https://www.youtube.com/watch?v=JnTa9XtvKmg', 'type': 'video'},
            {'course_code': 'MATH201', 'title': 'Vector Spaces and Matrices', 'url': 'https://example.com/linear-algebra-article', 'type': 'article'},
            {'course_code': 'MATH301', 'title': 'Real Analysis Full Lecture Series', 'url': 'https://www.youtube.com/watch?v=sraP_vHnfyU', 'type': 'video'},
            {'course_code': 'MATH301', 'title': 'Proof Writing in Analysis', 'url': 'https://example.com/real-analysis-guide.pdf', 'type': 'pdf'},
        ]
        
        for resource in resources:
            supabase.table('resources').insert(resource).execute()
        
        print("✓ Created resources")
        
        print("\n✓ Database seeding complete!")
        print(f"  - 2 lecturers")
        print(f"  - 5 students")
        print(f"  - 6 courses")
        print(f"  - 2 semesters")
        print(f"  - {len(all_enrollments)} enrollments")
        print(f"  - 12 resources")
        print("\nTest Credentials:")
        print("  Student: uche.okafor@student.edu / student123")
        print("  Lecturer: chioma.okonkwo@university.edu / lecturer123")
    
    except Exception as e:
        print(f"Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    seed_database()

