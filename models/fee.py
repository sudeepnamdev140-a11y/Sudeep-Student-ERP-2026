
from extensions import db


class Fee(db.Model):
    __tablename__ = "fees"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    fee_type = db.Column(
        db.String(100),
        nullable=False
    )

    amount = db.Column(
        db.Float,
        nullable=False
    )

    paid_amount = db.Column(
        db.Float,
        default=0
    )

    status = db.Column(
        db.String(30),
        default="Pending"
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False
    )

    discount_percentage = db.Column(
        db.Float,
        default=0,
        nullable=False
    )

    @property
    def payable_amount(self):
        if self.fee_type.strip().lower() in (
            "tuition",
            "tuition fee"
        ):
            return self.amount * (
                1 - self.discount_percentage / 100
            )

        return self.amount

    @property
    def discount_amount(self):
        return self.amount - self.payable_amount

    @property
    def remaining_amount(self):
        return max(
            0,
            self.payable_amount - (self.paid_amount or 0)
        )
