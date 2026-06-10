def calculate_grade(total_score):
    """
    Calculate grade and grade_point based on total_score.
    
    Grade scale:
    - A = 70-100 → 5.0
    - B = 60-69 → 4.0
    - C = 50-59 → 3.0
    - D = 45-49 → 2.0
    - E = 40-44 → 1.0
    - F = 0-39 → 0.0
    """
    if total_score is None:
        return None, None
    
    if total_score >= 70:
        return 'A', 5.0
    elif total_score >= 60:
        return 'B', 4.0
    elif total_score >= 50:
        return 'C', 3.0
    elif total_score >= 45:
        return 'D', 2.0
    elif total_score >= 40:
        return 'E', 1.0
    else:
        return 'F', 0.0


def calculate_gpa(results):
    """
    Calculate GPA for a single semester.
    GPA = sum(grade_point × credit_unit) / sum(credit_unit)
    
    Args:
        results: list of dicts or CourseResult objects with course info
    
    Returns:
        float: GPA value, or 0.0 if no valid results
    """
    total_weighted_points = 0.0
    total_credit_units = 0
    
    for result in results:
        grade_point = result.get('grade_point') if isinstance(result, dict) else result.grade_point
        
        # Get credit_unit from course info
        if isinstance(result, dict):
            course = result.get('course', {})
            if isinstance(course, dict):
                credit_unit = course.get('credit_unit')
            else:
                credit_unit = getattr(course, 'credit_unit', None)
        else:
            credit_unit = result.course.credit_unit
        
        if grade_point is not None and credit_unit:
            total_weighted_points += grade_point * credit_unit
            total_credit_units += credit_unit
    
    if total_credit_units == 0:
        return 0.0
    
    return round(total_weighted_points / total_credit_units, 2)


def calculate_cgpa(results):
    """
    Calculate CGPA across all semesters.
    CGPA = sum(grade_point × credit_unit across ALL semesters) /
           sum(credit_unit across ALL semesters)
    
    Args:
        results: list of dicts or CourseResult objects from all semesters
    
    Returns:
        float: CGPA value, or 0.0 if no valid results
    """
    return calculate_gpa(results)


def compute_and_store_result(result_dict):
    """
    Compute total_score, grade, and grade_point for a result dict.
    Does NOT commit to database.
    
    Scoring:
    - total_score = assignment(10%) + attendance(5%) + mid_semester(15%) +
                    quiz(10%) + exam_score(60%)
    - All components already in their max values (10, 5, 15, 10, 60),
      so total_score is just their sum
    
    Args:
        result_dict: dict with keys: assignment, attendance, mid_semester, quiz, exam_score
    
    Returns:
        dict: updated dict with total_score, grade, grade_point added
    """
    # Sum all score components
    components = [
        result_dict.get('assignment') or 0,
        result_dict.get('attendance') or 0,
        result_dict.get('mid_semester') or 0,
        result_dict.get('quiz') or 0,
        result_dict.get('exam_score') or 0,
    ]
    
    total_score = sum(components)
    grade, grade_point = calculate_grade(total_score)
    
    result_dict['total_score'] = total_score
    result_dict['grade'] = grade
    result_dict['grade_point'] = grade_point
    
    return result_dict

