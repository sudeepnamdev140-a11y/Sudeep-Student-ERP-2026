from datetime import date

from extensions import db


class Admission(db.Model):

    __tablename__ = "admissions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    admission_number = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    admission_date = db.Column(
        db.Date,
        default=date.today
    )

    status = db.Column(
        db.String(30),
        default="Approved"
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False
    )