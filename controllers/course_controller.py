from flask import Blueprint, render_template, request, redirect, url_for
from models.course_model import get_all_courses, create_course, delete_course

course_bp = Blueprint("course_bp", __name__)


@course_bp.route("/courses", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        create_course(
            course_code=request.form.get("course_code", "").strip().upper(),
            course_name=request.form.get("course_name", "").strip(),
            department=request.form.get("department", "").strip(),
            semester=request.form.get("semester", 1),
        )
        return redirect(url_for("course_bp.index"))

    courses = get_all_courses()
    return render_template("courses.html", courses=courses)


@course_bp.route("/courses/delete/<int:course_id>")
def delete(course_id):
    delete_course(course_id)
    return redirect(url_for("course_bp.index"))