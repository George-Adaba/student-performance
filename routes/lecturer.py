import csv
import io
from flask import Blueprint, render_template, request, g, jsonify
from supabase_client import supabase
from routes.auth import login_required
from logic.grades import compute_and_store_result

lecturer_bp = Blueprint('lecturer', __name__, url_prefix='/lecturer')


@lecturer_bp.before_request
def before_request():
    """Load user info for templates."""
    user_id = getattr(g, 'user_id', None)
    role = getattr(g, 'role', None)

    if user_id is not None and role == 'lecturer':
        try:
            lecturer_response = supabase.table('lecturers').select('*').eq('lecturer_id', user_id).execute()
            if lecturer_response.data and len(lecturer_response.data) > 0:
                g.user_name = lecturer_response.data[0]['name']
        except Exception:
            pass


@lecturer_bp.route('/dashboard', methods=['GET'])
@login_required('lecturer')
def dashboard():
    """
    GET /lecturer/dashboard
    
    Load lecturer record by g.user_id
    Load the single course where lecturer_id = g.user_id
    Get total enrolled students for that course in the active semester
    Get average total_score for that course in the active semester
    Get all student results for that course in the active semester
    Pass everything to lecturer/dashboard.html
    """
    try:
        # Load lecturer
        lecturer_response = supabase.table('lecturers').select('*').eq('lecturer_id', g.user_id).execute()
        if not lecturer_response.data or len(lecturer_response.data) == 0:
            return "Lecturer not found", 404
        lecturer = lecturer_response.data[0]
        
        # Load the single course assigned to this lecturer
        course_response = supabase.table('courses').select('*').eq('lecturer_id', g.user_id).execute()
        if not course_response.data or len(course_response.data) == 0:
            return "No course assigned", 404
        course = course_response.data[0]
        
        # Get active semester
        active_semester_response = supabase.table('semesters').select('*').eq('is_active', True).execute()
        active_semester = active_semester_response.data[0] if active_semester_response.data else None
        
        # Get enrolled students count in active semester
        enrolled_count = 0
        avg_score = 0.0
        student_results = []
        
        if active_semester:
            # Get enrollments for this course in active semester
            enrollments_response = supabase.table('enrollments').select('*').eq(
                'course_id', course['course_id']
            ).eq('semester_id', active_semester['semester_id']).execute()
            
            enrollments = enrollments_response.data if enrollments_response.data else []
            enrolled_count = len(enrollments)
            
            # Get results for all enrolled students
            for enrollment in enrollments:
                results_response = supabase.table('course_results').select(
                    '*, students(name, matric_no)'
                ).eq(
                    'student_id', enrollment['student_id']
                ).eq('course_id', course['course_id']).eq(
                    'semester_id', active_semester['semester_id']
                ).execute()
                
                if results_response.data and len(results_response.data) > 0:
                    row = results_response.data[0]
                    row['student'] = row.pop('students') if 'students' in row else {}
                    student_results.append(row)
            
            # Calculate average score
            if student_results:
                valid_scores = [r['total_score'] for r in student_results if r.get('total_score') is not None]
                if valid_scores:
                    avg_score = sum(valid_scores) / len(valid_scores)
                    avg_score = round(avg_score, 2)
        
        # Prepare data for student score bar chart
        # Bar chart: one bar per student showing total_score
        student_chart_data = []
        for result in student_results:
            student = result.get('student', {}) if isinstance(result, dict) else {}
            label = (student.get('name') or '').split()[0] if student.get('name') else student.get('matric_no', 'Student')
            student_chart_data.append({
                'label': label,
                'score': result.get('total_score') or 0,
            })
        
        active_sem_name = active_semester['semester_name'] if active_semester else "N/A"
        
        return render_template(
            'lecturer/dashboard.html',
            lecturer=lecturer,
            course=course,
            enrolled_count=enrolled_count,
            avg_score=avg_score,
            active_semester_name=active_sem_name,
            student_results=student_results,
            student_chart_data=student_chart_data,
        )
    except Exception as e:
        return f"Error: {str(e)}", 500


@lecturer_bp.route('/scores', methods=['GET'])
@login_required('lecturer')
def scores():
    """
    GET /lecturer/scores
    
    Load lecturer's single course server-side — do not accept course_id from client
    Load all semesters for the semester dropdown
    If semester_id provided as query param: load all enrolled students
    for that semester and their existing results if any
    Pass to lecturer/scores.html
    """
    try:
        # Load the single course assigned to this lecturer
        course_response = supabase.table('courses').select('*').eq('lecturer_id', g.user_id).execute()
        if not course_response.data or len(course_response.data) == 0:
            return "No course assigned", 404
        course = course_response.data[0]
        
        # Load all semesters
        semesters_response = supabase.table('semesters').select('*').execute()
        semesters = semesters_response.data if semesters_response.data else []
        
        # Query params
        semester_id = request.args.get('semester_id', type=int)
        
        # Load students and results if semester provided
        students_data = []
        selected_semester = None
        
        if semester_id:
            # Find selected semester
            for sem in semesters:
                if sem['semester_id'] == semester_id:
                    selected_semester = sem
                    break
            
            if selected_semester:
                # Get enrolled students for this course and semester
                enrollments_response = supabase.table('enrollments').select(
                    '*, students(student_id, name, matric_no)'
                ).eq('course_id', course['course_id']).eq(
                    'semester_id', semester_id
                ).execute()
                
                enrollments = enrollments_response.data if enrollments_response.data else []
                
                for enrollment in enrollments:
                    student = enrollment.get('students', {})
                    student_id = enrollment.get('student_id')
                    
                    # Fetch existing result
                    result_response = supabase.table('course_results').select('*').eq(
                        'student_id', student_id
                    ).eq('course_id', course['course_id']).eq(
                        'semester_id', semester_id
                    ).execute()
                    
                    result = result_response.data[0] if (result_response.data and len(result_response.data) > 0) else None
                    
                    students_data.append({
                        'student': student,
                        'result': result,
                    })
        
        return render_template(
            'lecturer/scores.html',
            course=course,
            semesters=semesters,
            selected_semester=selected_semester,
            students_data=students_data,
        )
    except Exception as e:
        return f"Error: {str(e)}", 500


@lecturer_bp.route('/scores', methods=['POST'])
@login_required('lecturer')
def scores_post():
    """
    POST /lecturer/scores
    
    Accept JSON body: {semester_id, scores: [{student_id, assignment,
    attendance, mid_semester, quiz, exam_score}]}
    Resolve course_id server-side from the lecturer's own course record
    Upsert each score into course_results, call compute_and_store_result()
    Commit all changes
    Return JSON {success: true, message: "Scores saved successfully"}
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    semester_id = data.get('semester_id')
    scores = data.get('scores', [])
    
    if not semester_id or not scores:
        return jsonify({'success': False, 'error': 'Missing required fields'}), 400
    
    try:
        # Resolve course_id server-side from lecturer's own course
        course_response = supabase.table('courses').select('*').eq('lecturer_id', g.user_id).execute()
        if not course_response.data or len(course_response.data) == 0:
            return jsonify({'success': False, 'error': 'No course assigned'}), 403
        course = course_response.data[0]
        
        for score_data in scores:
            student_id = score_data.get('student_id')
            
            # Prepare score dict
            score_dict = {
                'student_id': student_id,
                'course_id': course['course_id'],
                'semester_id': semester_id,
                'assignment': score_data.get('assignment'),
                'attendance': score_data.get('attendance'),
                'mid_semester': score_data.get('mid_semester'),
                'quiz': score_data.get('quiz'),
                'exam_score': score_data.get('exam_score'),
            }
            
            # Compute derived fields
            score_dict = compute_and_store_result(score_dict)
            
            # Upsert result
            supabase.table('course_results').upsert(
                score_dict,
                on_conflict='student_id,course_id,semester_id'
            ).execute()
        
        return jsonify({'success': True, 'message': 'Scores saved successfully'}), 200
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@lecturer_bp.route('/scores/template', methods=['GET'])
@login_required('lecturer')
def scores_template():
    """
    GET /lecturer/scores/template
    
    Accept query param: semester_id only
    Resolve course from lecturer's own record server-side
    Return downloadable CSV pre-filled with enrolled students
    Headers: student_id, matric_no, name, assignment, attendance,
    mid_semester, quiz, exam_score
    """
    try:
        semester_id = request.args.get('semester_id', type=int)
        
        if not semester_id:
            return "Missing semester_id", 400
        
        # Resolve course from lecturer's own record server-side
        course_response = supabase.table('courses').select('*').eq('lecturer_id', g.user_id).execute()
        if not course_response.data or len(course_response.data) == 0:
            return "No course assigned", 404
        course = course_response.data[0]
        
        # Get enrolled students
        enrollments_response = supabase.table('enrollments').select(
            '*, students(student_id, name, matric_no)'
        ).eq('course_id', course['course_id']).eq(
            'semester_id', semester_id
        ).execute()
        
        enrollments = enrollments_response.data if enrollments_response.data else []
        
        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Headers
        writer.writerow([
            'student_id', 'matric_no', 'name', 'assignment', 'attendance',
            'mid_semester', 'quiz', 'exam_score'
        ])
        
        # Data rows
        for enrollment in enrollments:
            student = enrollment.get('students', {})
            writer.writerow([
                student.get('student_id'),
                student.get('matric_no'),
                student.get('name'),
                '',  # assignment
                '',  # attendance
                '',  # mid_semester
                '',  # quiz
                '',  # exam_score
            ])
        
        # Return as download
        output.seek(0)
        return output.getvalue(), 200, {
            'Content-Disposition': f'attachment; filename=scores_template_{course["course_code"]}.csv',
            'Content-Type': 'text/csv',
        }
    except Exception as e:
        return f"Error: {str(e)}", 500


@lecturer_bp.route('/upload-csv', methods=['POST'])
@login_required('lecturer')
def upload_csv():
    """
    POST /lecturer/upload-csv
    
    Resolve course_id server-side from lecturer's own course
    Parse CSV, validate columns, upsert results, compute grades
    Return JSON {success: true, imported: N}
    """
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        semester_id = request.form.get('semester_id', type=int)
        
        if not semester_id:
            return jsonify({'success': False, 'error': 'Missing semester_id'}), 400
        
        # Resolve course_id server-side from lecturer's own course
        course_response = supabase.table('courses').select('*').eq('lecturer_id', g.user_id).execute()
        if not course_response.data or len(course_response.data) == 0:
            return jsonify({'success': False, 'error': 'No course assigned'}), 403
        course = course_response.data[0]
        
        stream = io.TextIOWrapper(file.stream, encoding='utf-8')
        reader = csv.DictReader(stream)
        
        imported = 0
        for row in reader:
            student_id = row.get('student_id')
            
            # Prepare score dict
            score_dict = {
                'student_id': int(student_id) if student_id else None,
                'course_id': course['course_id'],
                'semester_id': semester_id,
                'assignment': float(row.get('assignment', 0)) if row.get('assignment') else None,
                'attendance': float(row.get('attendance', 0)) if row.get('attendance') else None,
                'mid_semester': float(row.get('mid_semester', 0)) if row.get('mid_semester') else None,
                'quiz': float(row.get('quiz', 0)) if row.get('quiz') else None,
                'exam_score': float(row.get('exam_score', 0)) if row.get('exam_score') else None,
            }
            
            # Compute derived fields
            score_dict = compute_and_store_result(score_dict)
            
            # Upsert result
            supabase.table('course_results').upsert(
                score_dict,
                on_conflict='student_id,course_id,semester_id'
            ).execute()
            
            imported += 1
        
        return jsonify({'success': True, 'imported': imported}), 200
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@lecturer_bp.route('/analytics', methods=['GET'])
@login_required('lecturer')
def analytics():
    """GET /lecturer/analytics - cohort analytics page."""
    try:
        course_response = supabase.table('courses').select('*').eq('lecturer_id', g.user_id).execute()
        if not course_response.data:
            return "No course assigned", 404
        course = course_response.data[0]

        semesters_response = supabase.table('semesters').select('*').execute()
        semesters = semesters_response.data if semesters_response.data else []
        analytics_rows = []

        for sem in semesters:
            results_response = supabase.table('course_results').select(
                'total_score, grade'
            ).eq('course_id', course['course_id']).eq('semester_id', sem['semester_id']).execute()
            rows = results_response.data if results_response.data else []
            total_scores = [r.get('total_score') for r in rows if r.get('total_score') is not None]
            avg_score = (sum(total_scores) / len(total_scores)) if total_scores else 0
            pass_rate = 0
            if rows:
                passed = [r for r in rows if (r.get('grade') and r.get('grade') not in ['E', 'F'])]
                pass_rate = (len(passed) / len(rows)) * 100
            analytics_rows.append({
                'semester': f"{sem.get('semester_name', '')} {sem.get('academic_year', '')}".strip(),
                'avg_score': round(avg_score, 2),
                'pass_rate': round(pass_rate, 2),
                'submissions': len(rows),
            })

        return render_template('lecturer/analytics.html', course=course, analytics_rows=analytics_rows)
    except Exception as e:
        return f"Error: {str(e)}", 500


@lecturer_bp.route('/settings', methods=['GET'])
@login_required('lecturer')
def settings():
    """GET /lecturer/settings - display theme preferences."""
    return render_template('settings.html')

