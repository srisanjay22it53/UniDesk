_attendance_records = []


def get_all_attendance():
    return _attendance_records


def mark_attendance(student_id, course_id, attendance_date, status):
    for record in _attendance_records:
        if (
            record["student_id"] == int(student_id)
            and record["course_id"] == int(course_id)
            and record["attendance_date"] == attendance_date
        ):
            record["status"] = status
            return record

    new_id = max([r["id"] for r in _attendance_records], default=0) + 1
    entry = {
        "id": new_id,
        "student_id": int(student_id),
        "course_id": int(course_id),
        "attendance_date": attendance_date,
        "status": status,
    }
    _attendance_records.append(entry)
    return entry


def get_attendance_summary(students, courses):
    student_map = {s["id"]: s for s in students}
    course_map = {c["id"]: c for c in courses}

    rows = []
    for r in _attendance_records:
        student = student_map.get(r["student_id"])
        course = course_map.get(r["course_id"])
        if student and course:
            rows.append(
                {
                    "id": r["id"],
                    "student_name": student["full_name"],
                    "roll_no": student["roll_no"],
                    "course_name": course["course_name"],
                    "course_code": course["course_code"],
                    "attendance_date": r["attendance_date"],
                    "status": r["status"],
                }
            )

    total = len(_attendance_records)
    present_count = sum(1 for r in _attendance_records if r["status"] == "Present")
    percentage = round((present_count / total) * 100) if total > 0 else 0
    return rows, percentage

def get_student_attendance(student_id, courses):
    course_map = {c["id"]: c for c in courses}
    records = [r for r in _attendance_records if r["student_id"] == int(student_id)]

    detailed = []
    for r in records:
        course = course_map.get(r["course_id"])
        detailed.append(
            {
                "attendance_date": r["attendance_date"],
                "course_code": course["course_code"] if course else "N/A",
                "course_name": course["course_name"] if course else "Unknown Course",
                "status": r["status"],
            }
        )

    total = len(records)
    present = sum(1 for r in records if r["status"] == "Present")
    percentage = round((present / total) * 100) if total > 0 else 0
    return detailed, present, total, percentage