from flask import Blueprint, render_template, request, g
from supabase_client import supabase
from routes.auth import login_required
from logic.grades import calculate_gpa, calculate_cgpa
from logic.intelligence import get_at_risk_courses, get_recommendations

student_bp = Blueprint('student', __name__, url_prefix='/student')


@student_bp.before_request
def before_request():
    """Load user info for templates."""
    user_id = getattr(g, 'user_id', None)
    role = getattr(g, 'role', None)

    if user_id is not None and role == 'student':
        try:
            student_response = supabase.table('students').select('*').eq('student_id', user_id).execute()
            if student_response.data and len(student_response.data) > 0:
                g.user_name = student_response.data[0]['name']
        except Exception:
            pass


@student_bp.route('/dashboard', methods=['GET'])
@login_required('student')
def dashboard():
    """
    GET /student/dashboard
    
    Load student record by g.user_id
    Get active semester
    Load course_results for this student in the active semester
    Compute current GPA using logic/grades.py
    Load all results across all semesters, compute CGPA
    Build GPA trend list: [{semester_name, academic_year, gpa}] ordered
      chronologically
    Get at-risk courses using logic/intelligence.py
    Pass everything to student/dashboard.html
    """
    try:
        # Load student
        student_response = supabase.table('students').select('*').eq('student_id', g.user_id).execute()
        if not student_response.data or len(student_response.data) == 0:
            return "Student not found", 404
        student = student_response.data[0]
        
        # Get active semester
        active_semester_response = supabase.table('semesters').select('*').eq('is_active', True).execute()
        active_semester = active_semester_response.data[0] if active_semester_response.data else None
        
        # Current semester results with course info
        current_results = []
        current_results_raw = []
        if active_semester:
            current_results_response = supabase.table('course_results').select(
                '*, courses(course_code, course_title, credit_unit)'
            ).eq('student_id', g.user_id).eq('semester_id', active_semester['semester_id']).execute()
            
            current_results_raw = current_results_response.data if current_results_response.data else []
            # Flatten the nested course data for compatibility
            for result in current_results_raw:
                result['course'] = result.pop('courses') if 'courses' in result else {}
                current_results.append(result)
        
        # Current GPA
        current_gpa = calculate_gpa(current_results)
        
        # All results for CGPA
        all_results_response = supabase.table('course_results').select(
            '*, courses(credit_unit)'
        ).eq('student_id', g.user_id).execute()
        
        all_results = []
        if all_results_response.data:
            for result in all_results_response.data:
                result['course'] = result.pop('courses') if 'courses' in result else {}
                all_results.append(result)
        
        cgpa = calculate_cgpa(all_results)
        
        # GPA trend across all semesters
        gpa_trend = []
        semesters_response = supabase.table('semesters').select('*').execute()
        semesters = semesters_response.data if semesters_response.data else []
        
        for semester in sorted(semesters, key=lambda s: s.get('academic_year', '') + s.get('semester_name', '')):
            semester_results_response = supabase.table('course_results').select('*').eq(
                'student_id', g.user_id
            ).eq('semester_id', semester['semester_id']).execute()
            
            semester_results = semester_results_response.data if semester_results_response.data else []
            gpa = calculate_gpa(semester_results)
            gpa_trend.append({
                'semester_name': semester['semester_name'],
                'academic_year': semester['academic_year'],
                'gpa': gpa,
            })
        
        # At-risk courses
        at_risk_courses = get_at_risk_courses(current_results)
        
        # Total credit units earned
        total_credit_units = 0
        for result in all_results:
            if result.get('grade_point') is not None and result.get('grade_point', 0) > 0:
                course_info = result.get('course', {})
                if isinstance(course_info, dict) and course_info.get('credit_unit'):
                    total_credit_units += course_info['credit_unit']
        
        # Courses this semester
        courses_this_semester = len(current_results)
        
        # Serialize current results for JavaScript
        results_data = []
        for result in current_results:
            results_data.append({
                'id': result.get('result_id'),
                'total_score': result.get('total_score'),
                'course': {
                    'course_code': result.get('course', {}).get('course_code', ''),
                }
            })
        
        return render_template(
            'student/dashboard.html',
            student=student,
            active_semester=active_semester,
            current_gpa=current_gpa,
            cgpa=cgpa,
            gpa_trend=gpa_trend,
            current_results=current_results,
            results_data=results_data,
            at_risk_courses=at_risk_courses,
            total_credit_units=total_credit_units,
            courses_this_semester=courses_this_semester,
        )
    except Exception as e:
        return f"Error: {str(e)}", 500


@student_bp.route('/results', methods=['GET'])
@login_required('student')
def results():
    """
    GET /student/results
    
    Accept query param semester_id (default to active semester if not provided)
    Load all semesters for the dropdown
    Load results for selected semester
    Compute GPA for selected semester
    Get recommendations for any D, E, or F grades
    Pass everything to student/results.html
    """
    try:
        # Load student
        student_response = supabase.table('students').select('*').eq('student_id', g.user_id).execute()
        if not student_response.data or len(student_response.data) == 0:
            return "Student not found", 404
        student = student_response.data[0]
        
        # All semesters
        all_semesters_response = supabase.table('semesters').select('*').execute()
        all_semesters = all_semesters_response.data if all_semesters_response.data else []
        
        # Determine which semester to display
        semester_id = request.args.get('semester_id')
        if not semester_id:
            # Default to active semester
            active_semester_response = supabase.table('semesters').select('*').eq('is_active', True).execute()
            if active_semester_response.data and len(active_semester_response.data) > 0:
                semester_id = active_semester_response.data[0]['semester_id']
            elif all_semesters:
                semester_id = all_semesters[0]['semester_id']
        
        semester_id = int(semester_id) if semester_id else None
        selected_semester = None
        
        # Find selected semester
        if semester_id:
            for sem in all_semesters:
                if sem['semester_id'] == semester_id:
                    selected_semester = sem
                    break
        
        # Load results for selected semester
        selected_results = []
        if selected_semester:
            selected_results_response = supabase.table('course_results').select(
                '*, courses(course_code, course_title, credit_unit)'
            ).eq('student_id', g.user_id).eq('semester_id', semester_id).execute()
            
            if selected_results_response.data:
                for result in selected_results_response.data:
                    result['course'] = result.pop('courses') if 'courses' in result else {}
                    selected_results.append(result)
        
        # GPA for selected semester
        selected_gpa = calculate_gpa(selected_results)
        
        # Recommendations
        recommendations = get_recommendations(selected_results, supabase)
        
        return render_template(
            'student/results.html',
            student=student,
            all_semesters=all_semesters,
            selected_semester=selected_semester,
            selected_results=selected_results,
            selected_gpa=selected_gpa,
            recommendations=recommendations,
        )
    except Exception as e:
        return f"Error: {str(e)}", 500


@student_bp.route('/courses', methods=['GET'])
@login_required('student')
def courses():
    """GET /student/courses - course selection and target planner."""
    try:
        semesters_response = supabase.table('semesters').select('*').order('academic_year').execute()
        semesters = semesters_response.data if semesters_response.data else []

        selected_semester_id = request.args.get('semester_id', type=int)
        if not selected_semester_id:
            active_response = supabase.table('semesters').select('*').eq('is_active', True).execute()
            if active_response.data:
                selected_semester_id = active_response.data[0]['semester_id']

        courses = []
        if selected_semester_id:
            enrollments_response = supabase.table('enrollments').select(
                'course_id, courses(course_id, course_code, course_title, credit_unit)'
            ).eq('student_id', g.user_id).eq('semester_id', selected_semester_id).execute()

            if enrollments_response.data:
                courses = [row.get('courses', {}) for row in enrollments_response.data if row.get('courses')]

        return render_template(
            'student/courses.html',
            semesters=semesters,
            selected_semester_id=selected_semester_id,
            courses=courses,
        )
    except Exception as e:
        return f"Error: {str(e)}", 500


@student_bp.route('/analytics', methods=['GET'])
@login_required('student')
def analytics():
    """GET /student/analytics - student analytics workspace."""
    try:
        semesters_response = supabase.table('semesters').select('*').execute()
        semesters = semesters_response.data if semesters_response.data else []
        chart_rows = []

        for sem in semesters:
            results_response = supabase.table('course_results').select(
                'total_score, grade_point'
            ).eq('student_id', g.user_id).eq('semester_id', sem['semester_id']).execute()
            rows = results_response.data if results_response.data else []
            total_scores = [r.get('total_score') for r in rows if r.get('total_score') is not None]
            grade_points = [r.get('grade_point') for r in rows if r.get('grade_point') is not None]
            avg_score = (sum(total_scores) / len(total_scores)) if total_scores else 0
            gpa = (sum(grade_points) / len(grade_points)) if grade_points else 0
            chart_rows.append({
                'semester': f"{sem.get('semester_name', '')} {sem.get('academic_year', '')}".strip(),
                'avg_score': round(avg_score, 2),
                'gpa': round(gpa, 2),
            })

        return render_template('student/analytics.html', chart_rows=chart_rows)
    except Exception as e:
        return f"Error: {str(e)}", 500


@student_bp.route('/reports', methods=['GET'])
@login_required('student')
def reports():
    """GET /student/reports - report preview and download view."""
    try:
        results_response = supabase.table('course_results').select(
            '*, courses(course_code, course_title, credit_unit), semesters(semester_name, academic_year)'
        ).eq('student_id', g.user_id).execute()
        report_rows = []
        if results_response.data:
            for row in results_response.data:
                row['course'] = row.pop('courses') if 'courses' in row else {}
                row['semester'] = row.pop('semesters') if 'semesters' in row else {}
                report_rows.append(row)

        return render_template('student/reports.html', report_rows=report_rows)
    except Exception as e:
        return f"Error: {str(e)}", 500


@student_bp.route('/settings', methods=['GET'])
@login_required('student')
def settings():
    """GET /student/settings - display theme preferences."""
    return render_template('settings.html')

