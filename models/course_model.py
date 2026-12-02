_courses = [
    {
        "id": 1,
        "course_code": "CS301",
        "course_name": "Data Structures & Algorithms",
        "department": "Computer Science",
        "semester": 3,
    },
    {
        "id": 2,
        "course_code": "IT502",
        "course_name": "Database Management Systems",
        "department": "Information Technology",
        "semester": 5,
    },
]


def get_all_courses():
    return _courses


def get_course_by_id(course_id):
    for course in _courses:
        if course["id"] == course_id:
            return course
    return None


def create_course(course_code, course_name, department, semester):
    new_id = max([c["id"] for c in _courses], default=0) + 1
    course = {
        "id": new_id,
        "course_code": course_code,
        "course_name": course_name,
        "department": department,
        "semester": int(semester),
    }
    _courses.append(course)
    return course


def delete_course(course_id):
    global _courses
    _courses = [c for c in _courses if c["id"] != course_id]