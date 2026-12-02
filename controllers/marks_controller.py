from flask import Blueprint, render_template, request, redirect, url_for
from models.student_model import get_all_students
from models.course_model import get_all_courses
from models.marks_model import add_mark, delete_mark, get_marks_report

marks_bp = Blueprint("marks_bp", __name__)


@marks_bp.route("/marks", methods=["GET", "POST"])
def index():
    students = get_all_students()
    courses = get_all_courses()

    if request.method == "POST":
        add_mark(
            student_id=request.form.get("student_id"),
            course_id=request.form.get("course_id"),
            exam_type=request.form.get("exam_type", "Midterm").strip(),
            marks_obtained=request.form.get("marks_obtained", 0),
            max_marks=request.form.get("max_marks", 100),
        )
        return redirect(url_for("marks_bp.index"))

    report = get_marks_report(students, courses)
    return render_template(
        "marks.html",
        students=students,
        courses=courses,
        report=report,
    )


@marks_bp.route("/marks/delete/<int:mark_id>")
def delete(mark_id):
    delete_mark(mark_id)
    return redirect(url_for("marks_bp.index"))