# Temporary in-memory list (Later we will swap ONLY this file to use MySQL!)
_students = [
    {
        "id": 1,
        "roll_no": "CS101",
        "full_name": "Aarav Sharma",
        "department": "Computer Science",
        "semester": 3,
        "email": "aarav@college.edu",
        "phone": "9876543210",
        "image_file": "default.png",
    },
    {
        "id": 2,
        "roll_no": "IT204",
        "full_name": "Diya Menon",
        "department": "Information Technology",
        "semester": 5,
        "email": "diya@college.edu",
        "phone": "9123456780",
        "image_file": "default.png",
    },
]


def get_all_students():
    return _students


def get_student_by_id(student_id):
    for student in _students:
        if student["id"] == student_id:
            return student
    return None


def create_student(roll_no, full_name, department, semester, email, phone, image_file="default.png"):
    new_id = max([s["id"] for s in _students], default=0) + 1
    new_student = {
        "id": new_id,
        "roll_no": roll_no,
        "full_name": full_name,
        "department": department,
        "semester": int(semester),
        "email": email,
        "phone": phone,
        "image_file": image_file,
    }
    _students.append(new_student)
    return new_student


def update_student(student_id, roll_no, full_name, department, semester, email, phone, image_file=None):
    student = get_student_by_id(student_id)
    if not student:
        return None
    student["roll_no"] = roll_no
    student["full_name"] = full_name
    student["department"] = department
    student["semester"] = int(semester)
    student["email"] = email
    student["phone"] = phone
    if image_file:
        student["image_file"] = image_file
    return student


def delete_student(student_id):
    global _students
    _students = [s for s in _students if s["id"] != student_id]