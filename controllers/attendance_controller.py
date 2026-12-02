from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for
from models.student_model import get_all_students
from models.course_model import get_all_courses
from models.attendance_model import mark_attendance, get_attendance_summary

attendance_bp = Blueprint("attendance_bp", __name__)


@attendance_bp.route("/attendance", methods=["GET", "POST"])
def index():
    students = get_all_students()
    courses = get_all_courses()

    if request.method == "POST":
        attendance_date = request.form.get("attendance_date") or date.today().isoformat()
        course_id = request.form.get("course_id")

        for student in students:
            status = request.form.get(f"status_{student['id']}", "Present")
            mark_attendance(
                student_id=student["id"],
                course_id=course_id,
                attendance_date=attendance_date,
                status=status,
            )
        return redirect(url_for("attendance_bp.index"))

    records, avg_percentage = get_attendance_summary(students, courses)
    return render_template(
        "attendance.html",
        students=students,
        courses=courses,
        records=records,
        avg_percentage=avg_percentage,
        today_date=date.today().isoformat(),
    )