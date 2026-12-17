from extensions import db


class Examination(db.Model):

    __tablename__ = "examinations"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False
    )

    subject = db.Column(
        db.String(100),
        nullable=False
    )

    marks = db.Column(
        db.Float,
        nullable=False
    )

    max_marks = db.Column(
        db.Float,
        default=100
    )

    semester = db.Column(
        db.Integer,
        nullable=False
    )

    student = db.relationship(
        "Student",
        backref="examinations"
    )

    @property
    def percentage(self):

        if self.max_marks == 0:
            return 0

        return (self.marks / self.max_marks) * 100

    @property
    def grade(self):

        percentage = self.percentage

        if percentage >= 90:
            return "A+"
        elif percentage >= 80:
            return "A"
        elif percentage >= 70:
            return "B"
        elif percentage >= 60:
            return "C"
        elif percentage >= 50:
            return "D"
        else:
            return "F"