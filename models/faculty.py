from extensions import db


class Faculty(db.Model):

    __tablename__ = "faculties"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False
    )

    phone = db.Column(
        db.String(20),
        nullable=False
    )

    department_id = db.Column(
        db.Integer,
        db.ForeignKey("departments.id"),
        nullable=False
    )

    subject = db.Column(
        db.String(150),
        nullable=False
    )

    user = db.relationship(
        "User",
        backref=db.backref(
            "faculty_profile",
            uselist=False
        )
    )

    department = db.relationship(
        "Department",
        backref=db.backref(
            "faculty_members",
            lazy=True
        )
    )