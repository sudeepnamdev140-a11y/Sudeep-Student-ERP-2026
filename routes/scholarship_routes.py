
import os
import uuid
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from extensions import db

from models.student import Student
from models.fee import Fee

from models.scholarship import (
    Scholarship,
    ScholarshipApplication
)

from utils.decorators import role_required


scholarship_bp = Blueprint(
    "scholarship",
    __name__,
    url_prefix="/scholarship"
)

ALLOWED_EXTENSIONS = {
    "pdf",
    "jpg",
    "jpeg",
    "png"
}


def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


def update_student_tuition_discount(student_id):

    applications = ScholarshipApplication.query.filter_by(
        student_id=student_id,
        status="Approved"
    ).all()

    # Use the highest approved discount.
    # Discounts from multiple scholarships will not be added together.
    discount = max(
        [app.discount_percentage for app in applications],
        default=0
    )

    tuition_fees = Fee.query.filter_by(
        student_id=student_id
    ).all()

    for fee in tuition_fees:

        if fee.fee_type.strip().lower() in (
            "tuition",
            "tuition fee"
        ):

            fee.discount_percentage = discount

            if fee.paid_amount >= fee.payable_amount:
                fee.status = "Paid"
            else:
                fee.status = "Pending"


# ==========================================
# ADMIN SCHOLARSHIP DASHBOARD
# ==========================================

@scholarship_bp.route("/admin")
@login_required
@role_required("admin")
def admin_scholarships():

    scholarships = Scholarship.query.order_by(
        Scholarship.created_at.desc()
    ).all()

    total_applications = ScholarshipApplication.query.count()

    approved = ScholarshipApplication.query.filter_by(
        status="Approved"
    ).count()

    rejected = ScholarshipApplication.query.filter_by(
        status="Rejected"
    ).count()

    pending = ScholarshipApplication.query.filter_by(
        status="Pending"
    ).count()

    return render_template(
        "scholarship/admin_dashboard.html",
        scholarships=scholarships,
        total_applications=total_applications,
        approved=approved,
        rejected=rejected,
        pending=pending
    )


# ==========================================
# ADD SCHOLARSHIP
# ==========================================

@scholarship_bp.route(
    "/admin/add",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def add_scholarship():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        description = request.form.get(
            "description", ""
        ).strip()

        eligibility = request.form.get(
            "eligibility_criteria", ""
        ).strip()

        if not name:

            flash(
                "Scholarship name is required.",
                "danger"
            )

            return redirect(request.url)

        scholarship = Scholarship(
            name=name,
            description=description,
            eligibility_criteria=eligibility,
            status="Open"
        )

        db.session.add(scholarship)
        db.session.commit()

        flash(
            "Scholarship created successfully.",
            "success"
        )

        return redirect(
            url_for("scholarship.admin_scholarships")
        )

    return render_template(
        "scholarship/add_scholarship.html"
    )


# ==========================================
# CHANGE SCHOLARSHIP STATUS
# ==========================================

@scholarship_bp.route(
    "/admin/status/<int:scholarship_id>",
    methods=["POST"]
)
@login_required
@role_required("admin")
def update_scholarship_status(scholarship_id):

    scholarship = Scholarship.query.get_or_404(
        scholarship_id
    )

    status = request.form.get("status")

    if status not in ["Open", "Closed"]:

        flash(
            "Invalid scholarship status.",
            "danger"
        )

        return redirect(
            url_for("scholarship.admin_scholarships")
        )

    scholarship.status = status

    db.session.commit()

    flash(
        "Scholarship status updated.",
        "success"
    )

    return redirect(
        url_for("scholarship.admin_scholarships")
    )


# ==========================================
# VIEW SCHOLARSHIP APPLICANTS
# ==========================================

@scholarship_bp.route(
    "/admin/applicants/<int:scholarship_id>"
)
@login_required
@role_required("admin")
def view_applicants(scholarship_id):

    scholarship = Scholarship.query.get_or_404(
        scholarship_id
    )

    applications = ScholarshipApplication.query.filter_by(
        scholarship_id=scholarship_id
    ).order_by(
        ScholarshipApplication.applied_at.desc()
    ).all()

    return render_template(
        "scholarship/applicants.html",
        scholarship=scholarship,
        applications=applications
    )


# ==========================================
# APPROVE OR REJECT APPLICATION
# ==========================================

@scholarship_bp.route(
    "/admin/review/<int:application_id>",
    methods=["POST"]
)
@login_required
@role_required("admin")
def review_application(application_id):

    application = ScholarshipApplication.query.get_or_404(
        application_id
    )

    status = request.form.get("status")

    if status not in ["Approved", "Rejected"]:

        flash(
            "Invalid application status.",
            "danger"
        )

        return redirect(
            url_for(
                "scholarship.view_applicants",
                scholarship_id=application.scholarship_id
            )
        )

    if status == "Approved":

        try:
            discount = float(
                request.form.get("discount_percentage")
            )

        except (TypeError, ValueError):

            flash(
                "Enter a valid discount percentage.",
                "danger"
            )

            return redirect(
                url_for(
                    "scholarship.view_applicants",
                    scholarship_id=application.scholarship_id
                )
            )

        if discount < 0 or discount > 100:

            flash(
                "Discount must be between 0 and 100%.",
                "danger"
            )

            return redirect(
                url_for(
                    "scholarship.view_applicants",
                    scholarship_id=application.scholarship_id
                )
            )

        application.discount_percentage = discount

    else:

        application.discount_percentage = 0

    application.status = status

    application.admin_remarks = request.form.get(
        "admin_remarks", ""
    ).strip()

    application.reviewed_at = datetime.now()

    db.session.flush()

    update_student_tuition_discount(
        application.student_id
    )

    db.session.commit()

    flash(
        f"Application {status.lower()} successfully.",
        "success"
    )

    return redirect(
        url_for(
            "scholarship.view_applicants",
            scholarship_id=application.scholarship_id
        )
    )


# ==========================================
# STUDENT SCHOLARSHIP DASHBOARD
# ==========================================

@scholarship_bp.route("/student")
@login_required
@role_required("student")
def student_scholarships():

    student = Student.query.filter_by(
        email=current_user.username
    ).first()

    if not student:

        flash(
            "Student profile not found.",
            "danger"
        )

        return redirect(
            url_for("student.dashboard")
        )

    scholarships = Scholarship.query.filter_by(
        status="Open"
    ).order_by(
        Scholarship.created_at.desc()
    ).all()

    applications = ScholarshipApplication.query.filter_by(
        student_id=student.id
    ).all()

    applied_ids = [
        application.scholarship_id
        for application in applications
    ]

    return render_template(
        "scholarship/student_dashboard.html",
        student=student,
        scholarships=scholarships,
        applied_ids=applied_ids
    )


# ==========================================
# APPLY FOR SCHOLARSHIP
# ==========================================

@scholarship_bp.route(
    "/student/apply/<int:scholarship_id>",
    methods=["POST"]
)
@login_required
@role_required("student")
def apply_scholarship(scholarship_id):

    student = Student.query.filter_by(
        email=current_user.username
    ).first()

    if not student:

        flash(
            "Student profile not found.",
            "danger"
        )

        return redirect(
            url_for("student.dashboard")
        )

    scholarship = Scholarship.query.get_or_404(
        scholarship_id
    )

    if scholarship.status != "Open":

        flash(
            "This scholarship is currently closed.",
            "danger"
        )

        return redirect(
            url_for("scholarship.student_scholarships")
        )

    existing = ScholarshipApplication.query.filter_by(
        scholarship_id=scholarship_id,
        student_id=student.id
    ).first()

    if existing:

        flash(
            "You have already applied for this scholarship.",
            "warning"
        )

        return redirect(
            url_for("scholarship.student_scholarships")
        )

    file = request.files.get("proof_file")

    if not file or not file.filename:

        flash(
            "Please upload your proof document.",
            "danger"
        )

        return redirect(
            url_for("scholarship.student_scholarships")
        )

    if not allowed_file(file.filename):

        flash(
            "Only PDF, JPG, JPEG and PNG files are allowed.",
            "danger"
        )

        return redirect(
            url_for("scholarship.student_scholarships")
        )

    filename = secure_filename(file.filename)

    unique_filename = (
        uuid.uuid4().hex + "_" + filename
    )

    upload_folder = os.path.join(
        current_app.root_path,
        "static",
        "uploads",
        "scholarship_proofs"
    )

    os.makedirs(
        upload_folder,
        exist_ok=True
    )

    file.save(
        os.path.join(
            upload_folder,
            unique_filename
        )
    )

    application = ScholarshipApplication(
        scholarship_id=scholarship_id,
        student_id=student.id,
        proof_file=unique_filename,
        status="Pending",
        discount_percentage=0
    )

    db.session.add(application)
    db.session.commit()

    flash(
        "Scholarship application submitted successfully.",
        "success"
    )

    return redirect(
        url_for("scholarship.my_applications")
    )


# ==========================================
# STUDENT MY APPLICATIONS
# ==========================================

@scholarship_bp.route("/student/my-applications")
@login_required
@role_required("student")
def my_applications():

    student = Student.query.filter_by(
        email=current_user.username
    ).first()

    if not student:

        flash(
            "Student profile not found.",
            "danger"
        )

        return redirect(
            url_for("student.dashboard")
        )

    applications = ScholarshipApplication.query.filter_by(
        student_id=student.id
    ).order_by(
        ScholarshipApplication.applied_at.desc()
    ).all()

    return render_template(
        "scholarship/my_applications.html",
        applications=applications
    )
