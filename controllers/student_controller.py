import os
import re
from flask import Blueprint, render_template, request, redirect, url_for, current_app
from werkzeug.utils import secure_filename
from models.student_model import (
    get_all_students,
    get_student_by_id,
    create_student,
    update_student,
    delete_student,
)
from models.course_model import get_all_courses
from models.attendance_model import get_attendance_summary, get_student_attendance
from models.marks_model import get_student_marks

student_bp = Blueprint("student_bp", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
DEPARTMENTS = (
    "Computer Science",
    "Information Technology",
    "Electronics & Comm.",
    "Mechanical Engineering",
)


def _validate_student(data, image_file=None, student_id=None):
    errors = {}
    roll_no = data.get("roll_no", "").strip()
    full_name = data.get("full_name", "").strip()
    department = data.get("department", "").strip()
    semester = data.get("semester", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()

    if not roll_no:
        errors["roll_no"] = "Roll number is required."
    elif len(roll_no) < 3:
        errors["roll_no"] = "Roll number must be at least 3 characters."
    elif any(
        student["roll_no"].lower() == roll_no.lower()
        and (student_id is None or student["id"] != student_id)
        for student in get_all_students()
    ):
        errors["roll_no"] = "This roll number is already registered."

    if not full_name:
        errors["full_name"] = "Full name is required."
    elif len(full_name) < 2:
        errors["full_name"] = "Full name must be at least 2 characters."
    elif not re.fullmatch(r"[A-Za-z][A-Za-z .'’-]*", full_name):
        errors["full_name"] = "Enter a valid name using letters only."

    if department not in DEPARTMENTS:
        errors["department"] = "Select a valid department."

    if not semester or semester not in {str(value) for value in range(1, 9)}:
        errors["semester"] = "Select a semester from 1 to 8."

    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        errors["email"] = "Enter a valid email address."

    if phone and not re.fullmatch(r"\d{10}", phone):
        errors["phone"] = "Phone number must contain exactly 10 digits."

    if image_file and image_file.filename:
        extension = image_file.filename.rsplit(".", 1)[1].lower() if "." in image_file.filename else ""
        if extension not in ALLOWED_EXTENSIONS:
            errors["image"] = "Only PNG, JPG, JPEG, GIF, or WEBP images are allowed."
        else:
            image_file.stream.seek(0, os.SEEK_END)
            size = image_file.stream.tell()
            image_file.stream.seek(0)
            if size > 2 * 1024 * 1024:
                errors["image"] = "Profile image must be 2 MB or smaller."

    return errors


def _save_uploaded_image(file, roll_no):
    if file and file.filename and "." in file.filename:
        ext = file.filename.rsplit(".", 1)[1].lower()
        if ext in ALLOWED_EXTENSIONS:
            filename = secure_filename(f"{roll_no}_{file.filename}")
            upload_folder = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_folder, exist_ok=True)
            file.save(os.path.join(upload_folder, filename))
            return filename
    return None


@student_bp.route("/")
def dashboard():
    all_students = get_all_students()
    all_courses = get_all_courses()

    search_query = request.args.get("q", "").strip().lower()
    selected_dept = request.args.get("department", "").strip()
    selected_sem = request.args.get("semester", "").strip()

    filtered_students = all_students
    if search_query:
        filtered_students = [
            s
            for s in filtered_students
            if search_query in s["full_name"].lower()
            or search_query in s["roll_no"].lower()
            or search_query in (s.get("email") or "").lower()
        ]
    if selected_dept:
        filtered_students = [
            s for s in filtered_students if s["department"] == selected_dept
        ]
    if selected_sem:
        filtered_students = [
            s for s in filtered_students if str(s["semester"]) == selected_sem
        ]

    departments = sorted({s["department"] for s in all_students})
    _, avg_attendance = get_attendance_summary(all_students, all_courses)

    return render_template(
        "dashboard.html",
        total_students=len(all_students),
        departments_count=len(departments),
        departments=departments,
        courses_count=len(all_courses),
        avg_attendance=avg_attendance,
        students=filtered_students,
        search_query=request.args.get("q", "").strip(),
        selected_dept=selected_dept,
        selected_sem=selected_sem,
    )


@student_bp.route("/students/<int:student_id>")
def profile(student_id):
    student = get_student_by_id(student_id)
    if not student:
        return redirect(url_for("student_bp.dashboard"))

    all_courses = get_all_courses()
    relevant_courses = [
        c
        for c in all_courses
        if c["department"] == student["department"]
        and int(c["semester"]) == int(student["semester"])
    ]
    if not relevant_courses:
        relevant_courses = all_courses

    attendance_records, present_count, total_classes, attendance_pct = (
        get_student_attendance(student_id, all_courses)
    )
    marks_records, avg_marks_pct = get_student_marks(student_id, all_courses)

    return render_template(
        "student_profile.html",
        student=student,
        courses=relevant_courses,
        attendance_records=attendance_records,
        present_count=present_count,
        total_classes=total_classes,
        attendance_pct=attendance_pct,
        marks_records=marks_records,
        avg_marks_pct=avg_marks_pct,
    )


@student_bp.route("/students/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        form_data = {
            key: request.form.get(key, "").strip()
            for key in ("roll_no", "full_name", "department", "semester", "email", "phone")
        }
        uploaded_image = request.files.get("image")
        errors = _validate_student(form_data, uploaded_image)

        if errors:
            return render_template(
                "add_student.html",
                form_data=form_data,
                errors=errors,
            ), 400

        roll_no = form_data["roll_no"]
        image_file = _save_uploaded_image(uploaded_image, roll_no) or "default.png"

        create_student(
            roll_no=roll_no,
            full_name=form_data["full_name"],
            department=form_data["department"],
            semester=form_data["semester"],
            email=form_data["email"],
            phone=form_data["phone"],
            image_file=image_file,
        )
        return redirect(url_for("student_bp.dashboard"))

    return render_template("add_student.html", form_data={}, errors={})


@student_bp.route("/students/edit/<int:student_id>", methods=["GET", "POST"])
def edit(student_id):
    student = get_student_by_id(student_id)
    if not student:
        return redirect(url_for("student_bp.dashboard"))

    if request.method == "POST":
        form_data = {
            key: request.form.get(key, "").strip()
            for key in ("roll_no", "full_name", "department", "semester", "email", "phone")
        }
        uploaded_image = request.files.get("image")
        errors = _validate_student(form_data, uploaded_image, student_id)

        if errors:
            return render_template(
                "edit_student.html",
                student={**student, **form_data},
                form_data=form_data,
                errors=errors,
            ), 400

        roll_no = form_data["roll_no"]
        new_image = _save_uploaded_image(uploaded_image, roll_no)

        update_student(
            student_id=student_id,
            roll_no=roll_no,
            full_name=form_data["full_name"],
            department=form_data["department"],
            semester=form_data["semester"],
            email=form_data["email"],
            phone=form_data["phone"],
            image_file=new_image,
        )
        return redirect(url_for("student_bp.dashboard"))

    return render_template(
        "edit_student.html",
        student=student,
        form_data=student,
        errors={},
    )


@student_bp.route("/students/delete/<int:student_id>")
def delete(student_id):
    delete_student(student_id)
    return redirect(url_for("student_bp.dashboard"))