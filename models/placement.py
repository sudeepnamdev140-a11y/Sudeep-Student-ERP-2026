from datetime import datetime
from zoneinfo import ZoneInfo

from extensions import db


# Get current Indian Standard Time
def india_now():
    return datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).replace(tzinfo=None)


# ==========================================
# PLACEMENT DRIVE MODEL
# ==========================================

class PlacementDrive(db.Model):

    __tablename__ = "placement_drives"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    company_name = db.Column(
        db.String(150),
        nullable=False
    )

    job_role = db.Column(
        db.String(150),
        nullable=False
    )

    job_description = db.Column(
        db.Text
    )

    required_skills = db.Column(
        db.Text
    )

    package = db.Column(
        db.String(50)
    )

    # Example: "7,8" or "7"
    eligible_semesters = db.Column(
        db.String(20),
        nullable=False
    )

    registration_start = db.Column(
        db.DateTime,
        nullable=False
    )

    registration_deadline = db.Column(
        db.DateTime,
        nullable=False
    )

    # Open, Closed, Cancelled
    status = db.Column(
        db.String(20),
        nullable=False,
        default="Open"
    )

    created_at = db.Column(
        db.DateTime,
        default=india_now
    )

    applications = db.relationship(
        "PlacementApplication",
        back_populates="drive",
        cascade="all, delete-orphan"
    )

    placements = db.relationship(
        "StudentPlacement",
        back_populates="drive"
    )

    def allows_semester(self, semester):

        allowed = [
            value.strip()
            for value in self.eligible_semesters.split(",")
        ]

        return str(semester) in allowed


# ==========================================
# PLACEMENT APPLICATION MODEL
# ==========================================

class PlacementApplication(db.Model):

    __tablename__ = "placement_applications"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    drive_id = db.Column(
        db.Integer,
        db.ForeignKey("placement_drives.id"),
        nullable=False
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False
    )

    # Applied, Shortlisted, Selected, Rejected, Blocked
    status = db.Column(
        db.String(20),
        nullable=False,
        default="Applied"
    )

    applied_at = db.Column(
        db.DateTime,
        default=india_now
    )

    updated_at = db.Column(
        db.DateTime,
        default=india_now,
        onupdate=india_now
    )

    drive = db.relationship(
        "PlacementDrive",
        back_populates="applications"
    )

    student = db.relationship(
        "Student"
    )

    # One student can apply only once to a particular drive
    __table_args__ = (
        db.UniqueConstraint(
            "drive_id",
            "student_id",
            name="uq_placement_drive_student"
        ),
    )


# ==========================================
# FINAL STUDENT PLACEMENT MODEL
# ==========================================

class StudentPlacement(db.Model):

    __tablename__ = "student_placements"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False,
        unique=True
    )

    drive_id = db.Column(
        db.Integer,
        db.ForeignKey("placement_drives.id"),
        nullable=False
    )

    selected_at = db.Column(
        db.DateTime,
        default=india_now
    )

    # Student can see the result after admin publishes it
    result_published = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    student = db.relationship(
        "Student"
    )

    drive = db.relationship(
        "PlacementDrive",
        back_populates="placements"
    )