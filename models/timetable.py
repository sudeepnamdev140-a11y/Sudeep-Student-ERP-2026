
from extensions import db


class Timetable(db.Model):

    __tablename__ = "timetables"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    faculty_id = db.Column(
        db.Integer,
        db.ForeignKey("faculties.id"),
        nullable=False
    )

    subject = db.Column(
        db.String(150),
        nullable=False
    )

    department_id = db.Column(
        db.Integer,
        db.ForeignKey("departments.id"),
        nullable=False
    )

    semester = db.Column(
        db.Integer,
        nullable=False
    )

    day = db.Column(
        db.String(20),
        nullable=False
    )

    start_time = db.Column(
        db.Time,
        nullable=False
    )

    end_time = db.Column(
        db.Time,
        nullable=False
    )

    classroom = db.Column(
        db.String(50),
        nullable=False
    )

    faculty = db.relationship(
        "Faculty",
        backref=db.backref(
            "timetable_entries",
            lazy=True
        )
    )

    department = db.relationship(
        "Department",
        backref=db.backref(
            "timetable_entries",
            lazy=True
        )
    )
