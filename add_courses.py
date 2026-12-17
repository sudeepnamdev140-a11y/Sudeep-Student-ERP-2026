
from app import app
from extensions import db
from models.course import Course
from models.department import Department


courses_to_add = {

    "Computer Science and Engineering": [
        ("B.Tech CSE (Artificial Intelligence & ML)", "BTECH-CSE-AIML", 4),
        ("B.Tech CSE (Data Science)", "BTECH-CSE-DS", 4),
        ("B.Tech CSE (Cyber Security)", "BTECH-CSE-CS", 4),
        ("B.Tech CSE (Internet of Things)", "BTECH-CSE-IOT", 4),
        ("M.Tech Computer Science", "MTECH-CSE", 2)
    ],

    "Information Technology": [
        ("B.Tech IT (Cyber Security)", "BTECH-IT-CS", 4),
        ("B.Tech IT (Cloud Computing)", "BTECH-IT-CC", 4),
        ("B.Tech IT (Internet of Things)", "BTECH-IT-IOT", 4),
        ("B.Tech IT (Data Science)", "BTECH-IT-DS", 4),
        ("M.Tech Information Technology", "MTECH-IT", 2)
    ],

    "Electronics and Communication Engineering": [
        ("B.Tech ECE (VLSI Design)", "BTECH-ECE-VLSI", 4),
        ("B.Tech ECE (Embedded Systems)", "BTECH-ECE-ES", 4),
        ("B.Tech ECE (Communication Systems)", "BTECH-ECE-CS", 4),
        ("B.Tech ECE (Robotics)", "BTECH-ECE-ROB", 4),
        ("M.Tech VLSI Design", "MTECH-ECE-VLSI", 2)
    ],

    "Mechanical Engineering": [
        ("B.Tech Mechanical (Automobile Engineering)", "BTECH-ME-AUTO", 4),
        ("B.Tech Mechanical (Robotics)", "BTECH-ME-ROB", 4),
        ("M.Tech Thermal Engineering", "MTECH-ME-THERM", 2),
        ("M.Tech CAD/CAM", "MTECH-ME-CADCAM", 2),
        ("M.Tech Manufacturing Engineering", "MTECH-ME-MFG", 2)
    ],

    "Civil Engineering": [
        ("B.Tech Civil (Structural Engineering)", "BTECH-CE-STR", 4),
        ("B.Tech Civil (Environmental Engineering)", "BTECH-CE-ENV", 4),
        ("B.Tech Civil (Transportation Engineering)", "BTECH-CE-TRANS", 4),
        ("M.Tech Structural Engineering", "MTECH-CE-STR", 2),
        ("M.Tech Geotechnical Engineering", "MTECH-CE-GEO", 2)
    ]
}


with app.app_context():

    added = 0
    skipped = 0

    for department_name, course_list in courses_to_add.items():

        department = Department.query.filter_by(
            name=department_name
        ).first()

        if not department:
            print("Department not found:", department_name)
            continue

        print("\nDepartment:", department.name)

        for name, code, duration in course_list:

            existing = Course.query.filter_by(
                code=code
            ).first()

            if existing:
                print("Already exists:", name)
                skipped += 1
                continue

            course = Course(
                name=name,
                code=code,
                duration=duration,
                department_id=department.id
            )

            db.session.add(course)
            added += 1

            print("Added:", name)

    try:
        db.session.commit()

        print("\n================================")
        print("COURSE INSERTION COMPLETED")
        print("New courses added:", added)
        print("Courses skipped:", skipped)
        print("================================")

    except Exception as e:
        db.session.rollback()
        print("Error:", e)
