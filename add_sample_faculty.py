
from app import app
from extensions import db
from models.user import User
from models.faculty import Faculty
from models.department import Department


faculty_data = [

    {
        "name": "Rahul Sharma",
        "username": "rahul.sharma",
        "email": "rahul.sharma.faculty@example.com",
        "phone": "0000000001",
        "department": "Computer Science and Engineering",
        "subject": "Python Programming"
    },
    {
        "name": "Priya Verma",
        "username": "priya.verma",
        "email": "priya.verma.faculty@example.com",
        "phone": "0000000002",
        "department": "Computer Science and Engineering",
        "subject": "Data Structures"
    },
    {
        "name": "Amit Patel",
        "username": "amit.patel",
        "email": "amit.patel.faculty@example.com",
        "phone": "0000000003",
        "department": "Information Technology",
        "subject": "Cloud Computing"
    },
    {
        "name": "Neha Gupta",
        "username": "neha.gupta",
        "email": "neha.gupta.faculty@example.com",
        "phone": "0000000004",
        "department": "Information Technology",
        "subject": "Cyber Security"
    },
    {
        "name": "Ankit Jain",
        "username": "ankit.jain",
        "email": "ankit.jain.faculty@example.com",
        "phone": "0000000005",
        "department": "Electronics and Communication Engineering",
        "subject": "Digital Electronics"
    },
    {
        "name": "Sneha Mishra",
        "username": "sneha.mishra",
        "email": "sneha.mishra.faculty@example.com",
        "phone": "0000000006",
        "department": "Electronics and Communication Engineering",
        "subject": "Computer Networks"
    },
    {
        "name": "Rohit Mehta",
        "username": "rohit.mehta",
        "email": "rohit.mehta.faculty@example.com",
        "phone": "0000000007",
        "department": "Mechanical Engineering",
        "subject": "Thermodynamics"
    },
    {
        "name": "Pooja Yadav",
        "username": "pooja.yadav",
        "email": "pooja.yadav.faculty@example.com",
        "phone": "0000000008",
        "department": "Mechanical Engineering",
        "subject": "Manufacturing Engineering"
    },
    {
        "name": "Karan Singh",
        "username": "karan.singh",
        "email": "karan.singh.faculty@example.com",
        "phone": "0000000009",
        "department": "Civil Engineering",
        "subject": "Structural Engineering"
    },
    {
        "name": "Anjali Soni",
        "username": "anjali.soni",
        "email": "anjali.soni.faculty@example.com",
        "phone": "0000000010",
        "department": "Civil Engineering",
        "subject": "Surveying"
    }

]


with app.app_context():

    created_count = 0

    for data in faculty_data:

        department = Department.query.filter_by(
            name=data["department"]
        ).first()

        if not department:
            print("Department not found:", data["department"])
            continue

        user = User.query.filter_by(
            username=data["username"]
        ).first()

        if user:

            if user.role != "faculty":
                print("Username belongs to another role:", data["username"])
                continue

            if Faculty.query.filter_by(user_id=user.id).first():
                print("Already exists:", data["username"])
                continue

        else:

            user = User(
                username=data["username"],
                role="faculty"
            )

            user.set_password("Faculty@123")

            db.session.add(user)
            db.session.flush()

        existing_email = Faculty.query.filter_by(
            email=data["email"]
        ).first()

        if existing_email:
            print("Email already exists:", data["email"])
            continue

        faculty = Faculty(
            user_id=user.id,
            name=data["name"],
            email=data["email"],
            phone=data["phone"],
            department_id=department.id,
            subject=data["subject"]
        )

        db.session.add(faculty)

        created_count += 1

    db.session.commit()

    print("\n================================")
    print("FACULTY SETUP COMPLETED")
    print("================================")
    print("New faculty profiles created:", created_count)
    print("Total faculty profiles:", Faculty.query.count())
    print("Default password: Faculty@123")
    print("================================")
