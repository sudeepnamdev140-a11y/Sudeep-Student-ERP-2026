from app import app
from extensions import db
from models.user import User


with app.app_context():

    if User.query.count() == 0:

        admin = User(
            username="admin",
            role="admin"
        )
        admin.set_password("admin123")

        faculty = User(
            username="faculty",
            role="faculty"
        )
        faculty.set_password("faculty123")

        student = User(
            username="student@example.com",
            role="student"
        )
        student.set_password("student123")

        db.session.add(admin)
        db.session.add(faculty)
        db.session.add(student)

        db.session.commit()

        print("Default users created successfully.")

    else:
        print("Users already exist.")