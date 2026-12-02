import os
from flask import Flask
from controllers.student_controller import student_bp
from controllers.course_controller import course_bp
from controllers.attendance_controller import attendance_bp
from controllers.marks_controller import marks_bp

app = Flask(__name__)
app.config["SECRET_KEY"] = "unidesk-dev-secret"
app.config["UPLOAD_FOLDER"] = os.path.join("static", "uploads")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

app.register_blueprint(student_bp)
app.register_blueprint(course_bp)
app.register_blueprint(attendance_bp)
app.register_blueprint(marks_bp)

if __name__ == "__main__":
    app.run(debug=True)