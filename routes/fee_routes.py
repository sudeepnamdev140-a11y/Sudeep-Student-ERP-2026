from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required

from models.fee import Fee
from models.student import Student

from extensions import db
from utils.decorators import role_required


fee_bp = Blueprint(
    "fee",
    __name__,
    url_prefix="/fees"
)


# ==========================================
# FEE LIST
# ==========================================

@fee_bp.route("/")
@login_required
@role_required("admin", "faculty")
def list_fees():

    fees = Fee.query.all()

    return render_template(
        "fees/list.html",
        fees=fees
    )


# ==========================================
# ADD FEE
# ==========================================

@fee_bp.route("/add", methods=["GET", "POST"])
@login_required
@role_required("admin")
def add_fee():

    students = Student.query.all()

    if request.method == "POST":

        try:
            amount = float(
                request.form.get("amount")
            )

            paid_amount = float(
                request.form.get("paid_amount")
            )

        except (TypeError, ValueError):

            flash(
                "Please enter valid amounts.",
                "danger"
            )

            return redirect(request.url)

        if amount <= 0:

            flash(
                "Total amount must be greater than zero.",
                "danger"
            )

            return redirect(request.url)

        if paid_amount < 0:

            flash(
                "Paid amount cannot be negative.",
                "danger"
            )

            return redirect(request.url)

        if paid_amount > amount:

            flash(
                "Paid amount cannot exceed total amount.",
                "danger"
            )

            return redirect(request.url)

        if paid_amount == amount:
            status = "Paid"
        else:
            status = "Pending"

        fee = Fee(
            student_id=request.form.get("student_id"),
            fee_type=request.form.get("fee_type"),
            amount=amount,
            paid_amount=paid_amount,
            status=status
        )

        db.session.add(fee)
        db.session.commit()

        flash(
            "Fee record added successfully.",
            "success"
        )

        return redirect(
            url_for("fee.list_fees")
        )

    return render_template(
        "fees/form.html",
        students=students
    )


# ==========================================
# VIEW FEE
# ==========================================

@fee_bp.route("/<int:id>")
@login_required
@role_required("admin", "faculty")
def view_fee(id):

    fee = Fee.query.get_or_404(id)

    return render_template(
        "fees/view.html",
        fee=fee
    )


# ==========================================
# EDIT FEE
# ==========================================

@fee_bp.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def edit_fee(id):

    fee = Fee.query.get_or_404(id)

    students = Student.query.all()

    if request.method == "POST":

        try:
            amount = float(
                request.form.get("amount")
            )

            paid_amount = float(
                request.form.get("paid_amount")
            )

        except (TypeError, ValueError):

            flash(
                "Please enter valid amounts.",
                "danger"
            )

            return redirect(request.url)

        if amount <= 0:

            flash(
                "Total amount must be greater than zero.",
                "danger"
            )

            return redirect(request.url)

        if paid_amount < 0:

            flash(
                "Paid amount cannot be negative.",
                "danger"
            )

            return redirect(request.url)

        if paid_amount > amount:

            flash(
                "Paid amount cannot exceed total amount.",
                "danger"
            )

            return redirect(request.url)

        if paid_amount == amount:
            status = "Paid"
        else:
            status = "Pending"

        fee.student_id = request.form.get(
            "student_id"
        )

        fee.fee_type = request.form.get(
            "fee_type"
        )

        fee.amount = amount

        fee.paid_amount = paid_amount

        fee.status = status

        db.session.commit()

        flash(
            "Fee record updated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "fee.view_fee",
                id=fee.id
            )
        )

    return render_template(
        "fees/edit.html",
        fee=fee,
        students=students
    )


# ==========================================
# DELETE FEE
# ==========================================

@fee_bp.route(
    "/delete/<int:id>",
    methods=["POST"]
)
@login_required
@role_required("admin")
def delete_fee(id):

    fee = Fee.query.get_or_404(id)

    fee_type = fee.fee_type
    student_name = fee.student.name

    db.session.delete(fee)

    db.session.commit()

    flash(
        f"{fee_type} record for {student_name} deleted successfully.",
        "success"
    )

    return redirect(
        url_for("fee.list_fees")
    )