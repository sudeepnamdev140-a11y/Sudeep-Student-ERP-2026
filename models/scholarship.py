
from datetime import datetime

from extensions import db


class Scholarship(db.Model):
    __tablename__ = "scholarships"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(150), nullable=False)

    description = db.Column(db.Text)

    eligibility_criteria = db.Column(db.Text)

    status = db.Column(
        db.String(30),
        default="Open",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.now
    )

    applications = db.relationship(
        "ScholarshipApplication",
        back_populates="scholarship",
        cascade="all, delete-orphan"
    )


class ScholarshipApplication(db.Model):
    __tablename__ = "scholarship_applications"

    id = db.Column(db.Integer, primary_key=True)

    scholarship_id = db.Column(
        db.Integer,
        db.ForeignKey("scholarships.id"),
        nullable=False
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False
    )

    proof_file = db.Column(
        db.String(255),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        default="Pending",
        nullable=False
    )

    discount_percentage = db.Column(
        db.Float,
        default=0,
        nullable=False
    )

    admin_remarks = db.Column(db.Text)

    applied_at = db.Column(
        db.DateTime,
        default=datetime.now
    )

    reviewed_at = db.Column(db.DateTime)

    scholarship = db.relationship(
        "Scholarship",
        back_populates="applications"
    )

    student = db.relationship("Student")

    __table_args__ = (
        db.UniqueConstraint(
            "scholarship_id",
            "student_id",
            name="uq_scholarship_student"
        ),
    )
