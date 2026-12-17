from extensions import db


class HostelRoom(db.Model):

    __tablename__ = "hostel_rooms"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    room_number = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )

    block = db.Column(
        db.String(50)
    )

    capacity = db.Column(
        db.Integer,
        default=2
    )

    occupied = db.Column(
        db.Integer,
        default=0
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id")
    )

    student = db.relationship(
        "Student",
        backref="hostel_room"
    )