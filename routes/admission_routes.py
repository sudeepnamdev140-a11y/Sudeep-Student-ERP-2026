from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required

from models.admission import Admission
from models.student import Student

from extensions import db
from utils.decorators import role_required
from utils.helpers import parse_date


admission_bp = Blueprint(
    "admission",
    __name__,
    url_prefix="/admissions"
)


# ==========================================
# ADMISSION LIST
# ==========================================

@admission_bp.route("/")
@login_required
@role_required("admin", "faculty")
def list_admissions():

    admissions = Admission.query.all()

    return render_template(
        "admissions/list.html",
        admissions=admissions
    )


# ==========================================
# ADD ADMISSION
# ==========================================

@admission_bp.route("/add", methods=["GET", "POST"])
@login_required
@role_required("admin")
def add_admission():

    students = Student.query.all()

    if request.method == "POST":

        admission_number = (
            request.form.get("admission_number") or ""
        ).strip()

        student_id = (
            request.form.get("student_id") or ""
        ).strip()

        # Check duplicate admission number
        existing = Admission.query.filter_by(
            admission_number=admission_number
        ).first()

        if existing:

            flash(
                "Admission number already exists.",
                "danger"
            )

            return redirect(request.url)

        # Check duplicate student admission
        existing_student_admission = Admission.query.filter_by(
            student_id=student_id
        ).first()

        if existing_student_admission:

            student = Student.query.get(
                existing_student_admission.student_id
            )

            student_name = (
                student.name
                if student
                else "This student"
            )

            flash(
                f"{student_name} already has an admission record.",
                "danger"
            )

            return redirect(request.url)

        # Check selected student exists
        try:
            student = Student.query.get(
                int(student_id)
            )
        except (TypeError, ValueError):
            student = None

        if not student:

            flash(
                "Selected student does not exist.",
                "danger"
            )

            return redirect(request.url)

        admission = Admission(
            admission_number=admission_number,

            admission_date=parse_date(
                request.form.get("admission_date")
            ),

            status=request.form.get("status"),

            student_id=student_id
        )

        db.session.add(admission)

        db.session.commit()

        flash(
            "Admission record created.",
            "success"
        )

        return redirect(
            url_for(
                "admission.list_admissions"
            )
        )

    return render_template(
        "admissions/form.html",
        students=students
    )


# ==========================================
# VIEW ADMISSION
# ==========================================

@admission_bp.route("/<int:id>")
@login_required
@role_required("admin", "faculty")
def view_admission(id):

    admission = Admission.query.get_or_404(id)

    return render_template(
        "admissions/view.html",
        admission=admission
    )


# ==========================================
# EDIT ADMISSION
# ==========================================

@admission_bp.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def edit_admission(id):

    admission = Admission.query.get_or_404(id)

    students = Student.query.all()

    if request.method == "POST":

        admission_number = (
            request.form.get("admission_number") or ""
        ).strip()

        student_id = (
            request.form.get("student_id") or ""
        ).strip()

        # Check duplicate admission number
        existing = Admission.query.filter(
            Admission.id != id,
            Admission.admission_number == admission_number
        ).first()

        if existing:

            flash(
                "Admission number already exists.",
                "danger"
            )

            return redirect(request.url)

        # Check duplicate student admission
        existing_student_admission = Admission.query.filter(
            Admission.id != id,
            Admission.student_id == student_id
        ).first()

        if existing_student_admission:

            student = Student.query.get(
                existing_student_admission.student_id
            )

            student_name = (
                student.name
                if student
                else "This student"
            )

            flash(
                f"{student_name} already has another admission record.",
                "danger"
            )

            return redirect(request.url)

        # Check selected student exists
        try:
            student = Student.query.get(
                int(student_id)
            )
        except (TypeError, ValueError):
            student = None

        if not student:

            flash(
                "Selected student does not exist.",
                "danger"
            )

            return redirect(request.url)

        admission.admission_number = admission_number

        admission.admission_date = parse_date(
            request.form.get("admission_date")
        )

        admission.status = request.form.get(
            "status"
        )

        admission.student_id = student_id

        db.session.commit()

        flash(
            "Admission record updated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "admission.view_admission",
                id=admission.id
            )
        )

    return render_template(
        "admissions/edit.html",
        admission=admission,
        students=students
    )


# ==========================================
# DELETE ADMISSION
# ==========================================

@admission_bp.route(
    "/delete/<int:id>",
    methods=["POST"]
)
@login_required
@role_required("admin")
def delete_admission(id):

    admission = Admission.query.get_or_404(id)

    admission_number = admission.admission_number

    db.session.delete(admission)

    db.session.commit()

    flash(
        f"Admission '{admission_number}' deleted successfully.",
        "success"
    )

    return redirect(
        url_for(
            "admission.list_admissions"
        )
    )