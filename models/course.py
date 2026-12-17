from extensions import db


class Course(db.Model):

    __tablename__ = "courses"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    code = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    duration = db.Column(
        db.Integer,
        nullable=False,
        default=4
    )

    department_id = db.Column(
        db.Integer,
        db.ForeignKey("departments.id"),
        nullable=False
    )

    students = db.relationship(
        "Student",
        backref="course",
        lazy=True
    )