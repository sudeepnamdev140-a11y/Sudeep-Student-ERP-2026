
from app import app
from models.department import Department
from models.course import Course

with app.app_context():

    print("\n========== DEPARTMENTS ==========\n")

    departments = Department.query.all()

    for department in departments:
        print(
            "Department ID:", department.id,
            "| Name:", department.name
        )

    print("\n========== COURSES ==========\n")

    courses = Course.query.all()

    for course in courses:
        print(
            "Course ID:", course.id,
            "| Name:", course.name,
            "| Code:", course.code,
            "| Department ID:", course.department_id
        )

    print("\nTotal Courses:", len(courses))
