from extensions import db


class Department(db.Model):

    __tablename__ = "departments"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    code = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )

    students = db.relationship(
        "Student",
        backref="department",
        lazy=True
    )

    courses = db.relationship(
        "Course",
        backref="department",
        lazy=True
    )