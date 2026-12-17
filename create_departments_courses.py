from app import app
from extensions import db
from models.department import Department
from models.course import Course


with app.app_context():

    # -------------------------
    # Departments
    # -------------------------

    departments_data = [
        {"name": "Computer Science and Engineering", "code": "CSE"},
        {"name": "Information Technology", "code": "IT"},
        {"name": "Electronics and Communication Engineering", "code": "ECE"},
        {"name": "Mechanical Engineering", "code": "ME"},
        {"name": "Civil Engineering", "code": "CE"},
    ]

    for data in departments_data:

        department = Department.query.filter_by(
            code=data["code"]
        ).first()

        if not department:
            department = Department(
                name=data["name"],
                code=data["code"]
            )

            db.session.add(department)

    db.session.commit()


    # -------------------------
    # Courses
    # -------------------------

    cse = Department.query.filter_by(code="CSE").first()
    it = Department.query.filter_by(code="IT").first()
    ece = Department.query.filter_by(code="ECE").first()
    me = Department.query.filter_by(code="ME").first()
    ce = Department.query.filter_by(code="CE").first()


    courses_data = [
        {
            "name": "B.Tech Computer Science and Engineering",
            "code": "BTECH-CSE",
            "duration": 4,
            "department": cse
        },
        {
            "name": "B.Tech Information Technology",
            "code": "BTECH-IT",
            "duration": 4,
            "department": it
        },
        {
            "name": "B.Tech Electronics and Communication Engineering",
            "code": "BTECH-ECE",
            "duration": 4,
            "department": ece
        },
        {
            "name": "B.Tech Mechanical Engineering",
            "code": "BTECH-ME",
            "duration": 4,
            "department": me
        },
        {
            "name": "B.Tech Civil Engineering",
            "code": "BTECH-CE",
            "duration": 4,
            "department": ce
        }
    ]


    for data in courses_data:

        course = Course.query.filter_by(
            code=data["code"]
        ).first()

        if not course:
            course = Course(
                name=data["name"],
                code=data["code"],
                duration=data["duration"],
                department_id=data["department"].id
            )

            db.session.add(course)

    db.session.commit()


    print("Departments and courses created successfully.")

    print("\nDepartments:")
    for department in Department.query.all():
        print(
            department.id,
            department.name,
            department.code
        )

    print("\nCourses:")
    for course in Course.query.all():
        print(
            course.id,
            course.name,
            course.code
        )