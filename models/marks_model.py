_marks_records = []


def _calculate_grade(percentage):
    if percentage >= 90:
        return "A+"
    if percentage >= 80:
        return "A"
    if percentage >= 70:
        return "B"
    if percentage >= 60:
        return "C"
    if percentage >= 50:
        return "D"
    return "F"


def add_mark(student_id, course_id, exam_type, marks_obtained, max_marks=100):
    obtained = float(marks_obtained)
    maximum = float(max_marks) if float(max_marks) > 0 else 100.0
    percentage = round((obtained / maximum) * 100, 1)
    grade = _calculate_grade(percentage)

    new_id = max([m["id"] for m in _marks_records], default=0) + 1
    record = {
        "id": new_id,
        "student_id": int(student_id),
        "course_id": int(course_id),
        "exam_type": exam_type,
        "marks_obtained": obtained,
        "max_marks": maximum,
        "percentage": percentage,
        "grade": grade,
    }
    _marks_records.append(record)
    return record


def delete_mark(mark_id):
    global _marks_records
    _marks_records = [m for m in _marks_records if m["id"] != mark_id]


def get_marks_report(students, courses):
    student_map = {s["id"]: s for s in students}
    course_map = {c["id"]: c for c in courses}

    report = []
    for m in _marks_records:
        student = student_map.get(m["student_id"])
        course = course_map.get(m["course_id"])
        if student and course:
            report.append(
                {
                    "id": m["id"],
                    "student_name": student["full_name"],
                    "roll_no": student["roll_no"],
                    "course_code": course["course_code"],
                    "course_name": course["course_name"],
                    "exam_type": m["exam_type"],
                    "marks_obtained": m["marks_obtained"],
                    "max_marks": m["max_marks"],
                    "percentage": m["percentage"],
                    "grade": m["grade"],
                }
            )
    return report

def get_student_marks(student_id, courses):
    course_map = {c["id"]: c for c in courses}
    records = [m for m in _marks_records if m["student_id"] == int(student_id)]

    detailed = []
    for m in records:
        course = course_map.get(m["course_id"])
        detailed.append(
            {
                "id": m["id"],
                "course_code": course["course_code"] if course else "N/A",
                "course_name": course["course_name"] if course else "Unknown Course",
                "exam_type": m["exam_type"],
                "marks_obtained": m["marks_obtained"],
                "max_marks": m["max_marks"],
                "percentage": m["percentage"],
                "grade": m["grade"],
            }
        )

    avg_percentage = (
        round(sum(item["percentage"] for item in detailed) / len(detailed), 1)
        if detailed
        else 0.0
    )
    return detailed, avg_percentage