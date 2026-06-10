def get_at_risk_courses(results):
    """
    Flag any course where total_score < 45 OR exam_score < 35 as at-risk.
    
    Args:
        results: list of dicts or CourseResult objects
    
    Returns:
        list of dicts with keys: course_code, course_title, total_score, reason
    """
    at_risk = []
    
    for result in results:
        reasons = []
        
        # Handle both dict and object formats
        if isinstance(result, dict):
            total_score = result.get('total_score')
            exam_score = result.get('exam_score')
            course = result.get('course', {})
            if isinstance(course, dict):
                course_code = course.get('course_code', '')
                course_title = course.get('course_title', '')
            else:
                course_code = getattr(course, 'course_code', '')
                course_title = getattr(course, 'course_title', '')
        else:
            total_score = result.total_score
            exam_score = result.exam_score
            course_code = result.course.course_code
            course_title = result.course.course_title
        
        if total_score is not None and total_score < 45:
            reasons.append('Total score below 45')
        
        if exam_score is not None and exam_score < 35:
            reasons.append('Exam score below 35')
        
        if reasons:
            at_risk.append({
                'course_code': course_code,
                'course_title': course_title,
                'total_score': total_score,
                'reason': ' / '.join(reasons),
            })
    
    return at_risk


def get_recommendations(results, supabase_client):
    """
    When a student's grade in a course is D, E, or F, surface up to 3
    resources for that course from the resources table, matched by course_code.
    
    Args:
        results: list of dicts or CourseResult objects
        supabase_client: supabase client for querying resources
    
    Returns:
        dict of course_code -> list of resource dicts
        Each resource dict has: resource_id, title, url, type
    """
    recommendations = {}
    
    for result in results:
        # Handle both dict and object formats
        if isinstance(result, dict):
            grade = result.get('grade')
            course = result.get('course', {})
            if isinstance(course, dict):
                course_code = course.get('course_code', '')
            else:
                course_code = getattr(course, 'course_code', '')
        else:
            grade = result.grade
            course_code = result.course.course_code
        
        if grade and grade in ['D', 'E', 'F']:
            try:
                # Query up to 3 resources for this course_code
                resources_response = supabase_client.table('resources').select('*').eq(
                    'course_code', course_code
                ).limit(3).execute()
                
                if resources_response.data and len(resources_response.data) > 0:
                    recommendations[course_code] = [
                        {
                            'resource_id': r['resource_id'],
                            'title': r['title'],
                            'url': r['url'],
                            'type': r['type'],
                        }
                        for r in resources_response.data
                    ]
            except Exception:
                pass
    
    return recommendations

