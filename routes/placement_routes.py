
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required, current_user

from extensions import db

from models.student import Student

from models.placement import (
    PlacementDrive,
    PlacementApplication,
    StudentPlacement
)

from utils.decorators import role_required


placement_bp = Blueprint(
    "placement",
    __name__,
    url_prefix="/placement"
)


# =====================================================
# INDIA TIME
# =====================================================

def india_now():
    return datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).replace(tzinfo=None)


def parse_datetime(value):
    return datetime.strptime(
        value,
        "%Y-%m-%dT%H:%M"
    )


# =====================================================
# ADMIN: VIEW ALL PLACEMENT DRIVES
# =====================================================

@placement_bp.route("/admin/drives")
@login_required
@role_required("admin")
def admin_drives():

    drives = PlacementDrive.query.order_by(
        PlacementDrive.created_at.desc()
    ).all()

    return render_template(
        "placement/admin_drives.html",
        drives=drives
    )


# =====================================================
# ADMIN: ADD NEW PLACEMENT DRIVE
# =====================================================

@placement_bp.route("/admin/add-drive", methods=["GET", "POST"])
@login_required
@role_required("admin")
def add_drive():

    if request.method == "POST":

        company_name = request.form.get(
            "company_name", ""
        ).strip()

        job_role = request.form.get(
            "job_role", ""
        ).strip()

        job_description = request.form.get(
            "job_description", ""
        ).strip()

        required_skills = request.form.get(
            "required_skills", ""
        ).strip()

        package = request.form.get(
            "package", ""
        ).strip()

        eligible_semesters = request.form.getlist(
            "eligible_semesters"
        )

        start_value = request.form.get(
            "registration_start"
        )

        deadline_value = request.form.get(
            "registration_deadline"
        )

        if not company_name or not job_role:
            flash(
                "Company name and job role are required.",
                "danger"
            )
            return redirect(url_for("placement.add_drive"))

        if not eligible_semesters:
            flash(
                "Select at least one eligible semester.",
                "danger"
            )
            return redirect(url_for("placement.add_drive"))

        if any(value not in ["7", "8"] for value in eligible_semesters):
            flash(
                "Only semesters 7 and 8 are allowed.",
                "danger"
            )
            return redirect(url_for("placement.add_drive"))

        try:
            registration_start = parse_datetime(start_value)
            registration_deadline = parse_datetime(deadline_value)

        except (ValueError, TypeError):
            flash(
                "Please enter valid registration dates.",
                "danger"
            )
            return redirect(url_for("placement.add_drive"))

        if registration_deadline <= registration_start:
            flash(
                "Deadline must be after registration start.",
                "danger"
            )
            return redirect(url_for("placement.add_drive"))

        if registration_deadline <= india_now():
            flash(
                "Registration deadline must be in the future.",
                "danger"
            )
            return redirect(url_for("placement.add_drive"))

        drive = PlacementDrive(
            company_name=company_name,
            job_role=job_role,
            job_description=job_description,
            required_skills=required_skills,
            package=package,
            eligible_semesters=",".join(eligible_semesters),
            registration_start=registration_start,
            registration_deadline=registration_deadline,
            status="Open"
        )

        try:
            db.session.add(drive)
            db.session.commit()

            flash(
                "Placement drive created successfully!",
                "success"
            )

        except Exception:
            db.session.rollback()
            flash(
                "Unable to create placement drive.",
                "danger"
            )

        return redirect(url_for("placement.admin_drives"))

    return render_template("placement/add_drive.html")


# =====================================================
# ADMIN: UPDATE PLACEMENT DRIVE STATUS
# =====================================================

@placement_bp.route(
    "/admin/drive/<int:drive_id>/status",
    methods=["POST"]
)
@login_required
@role_required("admin")
def update_drive_status(drive_id):

    drive = PlacementDrive.query.get_or_404(drive_id)

    new_status = request.form.get(
        "status", ""
    ).strip()

    allowed_statuses = [
        "Open",
        "Closed",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:
        flash(
            "Invalid placement drive status.",
            "danger"
        )
        return redirect(url_for("placement.admin_drives"))

    drive.status = new_status

    try:
        db.session.commit()

        flash(
            f"{drive.company_name} drive status updated to {new_status}.",
            "success"
        )

    except Exception:
        db.session.rollback()
        flash(
            "Unable to update drive status.",
            "danger"
        )

    return redirect(url_for("placement.admin_drives"))


# =====================================================
# ADMIN: VIEW APPLICANTS
# =====================================================

@placement_bp.route(
    "/admin/drive/<int:drive_id>/applicants"
)
@login_required
@role_required("admin")
def view_applicants(drive_id):

    drive = PlacementDrive.query.get_or_404(drive_id)

    applications = PlacementApplication.query.filter_by(
        drive_id=drive.id
    ).order_by(
        PlacementApplication.applied_at.desc()
    ).all()

    return render_template(
        "placement/applicants.html",
        drive=drive,
        applications=applications
    )


# =====================================================
# ADMIN: SHORTLIST OR REJECT APPLICATION
# =====================================================

@placement_bp.route(
    "/admin/application/<int:application_id>/status",
    methods=["POST"]
)
@login_required
@role_required("admin")
def update_application_status(application_id):

    application = PlacementApplication.query.get_or_404(
        application_id
    )

    if StudentPlacement.query.filter_by(
        student_id=application.student_id
    ).first():

        flash(
            "This student has already been finally selected.",
            "warning"
        )

        return redirect(
            url_for(
                "placement.view_applicants",
                drive_id=application.drive_id
            )
        )

    new_status = request.form.get(
        "status", ""
    ).strip()

    if new_status not in ["Shortlisted", "Rejected"]:
        flash(
            "Invalid application status.",
            "danger"
        )

        return redirect(
            url_for(
                "placement.view_applicants",
                drive_id=application.drive_id
            )
        )

    application.status = new_status

    try:
        db.session.commit()
        flash(
            "Application status updated successfully.",
            "success"
        )

    except Exception:
        db.session.rollback()
        flash(
            "Unable to update application status.",
            "danger"
        )

    return redirect(
        url_for(
            "placement.view_applicants",
            drive_id=application.drive_id
        )
    )


# =====================================================
# ADMIN: FINAL STUDENT SELECTION
# =====================================================

@placement_bp.route(
    "/admin/application/<int:application_id>/select",
    methods=["POST"]
)
@login_required
@role_required("admin")
def select_student(application_id):

    application = PlacementApplication.query.get_or_404(
        application_id
    )

    existing_selection = StudentPlacement.query.filter_by(
        student_id=application.student_id
    ).first()

    if existing_selection:
        flash(
            "Student is already placed.",
            "warning"
        )

        return redirect(
            url_for(
                "placement.view_applicants",
                drive_id=application.drive_id
            )
        )

    if application.status not in ["Applied", "Shortlisted"]:
        flash(
            "This application cannot be selected.",
            "danger"
        )

        return redirect(
            url_for(
                "placement.view_applicants",
                drive_id=application.drive_id
            )
        )

    try:

        placement = StudentPlacement(
            student_id=application.student_id,
            drive_id=application.drive_id,
            result_published=False
        )

        db.session.add(placement)

        application.status = "Selected"

        other_applications = PlacementApplication.query.filter(
            PlacementApplication.student_id == application.student_id,
            PlacementApplication.id != application.id,
            PlacementApplication.status.in_([
                "Applied",
                "Shortlisted"
            ])
        ).all()

        for other in other_applications:
            other.status = "Blocked"

        db.session.commit()

        flash(
            "Student selected successfully. Publish the result from Placement Results.",
            "success"
        )

    except Exception:
        db.session.rollback()

        flash(
            "Unable to select student. Please try again.",
            "danger"
        )

    return redirect(
        url_for(
            "placement.view_applicants",
            drive_id=application.drive_id
        )
    )


# =====================================================
# ADMIN: VIEW PLACEMENT RESULTS
# =====================================================

@placement_bp.route("/admin/results")
@login_required
@role_required("admin")
def admin_results():

    placements = StudentPlacement.query.order_by(
        StudentPlacement.selected_at.desc()
    ).all()

    return render_template(
        "placement/admin_results.html",
        placements=placements
    )


# =====================================================
# ADMIN: PUBLISH PLACEMENT RESULT
# =====================================================

@placement_bp.route(
    "/admin/result/<int:placement_id>/publish",
    methods=["POST"]
)
@login_required
@role_required("admin")
def publish_result(placement_id):

    placement = StudentPlacement.query.get_or_404(
        placement_id
    )

    if placement.result_published:
        flash(
            "This placement result is already published.",
            "info"
        )
        return redirect(url_for("placement.admin_results"))

    try:
        placement.result_published = True

        db.session.commit()

        flash(
            "Placement result published successfully.",
            "success"
        )

    except Exception:
        db.session.rollback()

        flash(
            "Unable to publish placement result.",
            "danger"
        )

    return redirect(url_for("placement.admin_results"))


# =====================================================
# STUDENT: VIEW ELIGIBLE PLACEMENT DRIVES
# =====================================================

@placement_bp.route("/student/drives")
@login_required
@role_required("student")
def student_drives():

    student = Student.query.filter_by(
        email=current_user.username
    ).first()

    if not student:
        flash(
            "Student profile not found.",
            "danger"
        )
        return redirect(url_for("student.dashboard"))

    already_selected = StudentPlacement.query.filter_by(
        student_id=student.id
    ).first()

    eligible = student.semester in [7, 8]

    drives = []

    if eligible and not already_selected:

        now = india_now()

        drives = PlacementDrive.query.filter(
            PlacementDrive.status == "Open",
            PlacementDrive.registration_start <= now,
            PlacementDrive.registration_deadline >= now
        ).order_by(
            PlacementDrive.registration_deadline.asc()
        ).all()

        drives = [
            drive for drive in drives
            if drive.allows_semester(student.semester)
        ]

    return render_template(
        "placement/student_drives.html",
        student=student,
        drives=drives,
        eligible=eligible,
        selected=bool(already_selected)
    )


# =====================================================
# STUDENT: APPLY FOR PLACEMENT DRIVE
# =====================================================

@placement_bp.route(
    "/student/apply/<int:drive_id>",
    methods=["POST"]
)
@login_required
@role_required("student")
def apply_for_drive(drive_id):

    student = Student.query.filter_by(
        email=current_user.username
    ).first()

    if not student:
        flash(
            "Student profile not found.",
            "danger"
        )
        return redirect(url_for("student.dashboard"))

    if student.semester not in [7, 8]:
        flash(
            "Only semester 7 and 8 students can apply.",
            "danger"
        )
        return redirect(url_for("placement.student_drives"))

    if StudentPlacement.query.filter_by(
        student_id=student.id
    ).first():

        flash(
            "You are already placed. Further applications are blocked.",
            "warning"
        )
        return redirect(url_for("placement.student_drives"))

    drive = PlacementDrive.query.get_or_404(drive_id)

    now = india_now()

    if drive.status != "Open":
        flash(
            "This placement drive is not open.",
            "warning"
        )
        return redirect(url_for("placement.student_drives"))

    if now < drive.registration_start:
        flash(
            "Registration has not started yet.",
            "warning"
        )
        return redirect(url_for("placement.student_drives"))

    if now > drive.registration_deadline:
        flash(
            "Registration deadline has passed.",
            "warning"
        )
        return redirect(url_for("placement.student_drives"))

    if not drive.allows_semester(student.semester):
        flash(
            "You are not eligible for this company.",
            "danger"
        )
        return redirect(url_for("placement.student_drives"))

    existing_application = PlacementApplication.query.filter_by(
        drive_id=drive.id,
        student_id=student.id
    ).first()

    if existing_application:
        flash(
            "You have already applied for this drive.",
            "warning"
        )
        return redirect(url_for("placement.student_drives"))

    application = PlacementApplication(
        drive_id=drive.id,
        student_id=student.id,
        status="Applied"
    )

    try:
        db.session.add(application)
        db.session.commit()

        flash(
            "Application submitted successfully!",
            "success"
        )

    except Exception:
        db.session.rollback()

        flash(
            "Unable to submit application.",
            "danger"
        )

    return redirect(url_for("placement.my_applications"))


# =====================================================
# STUDENT: VIEW MY APPLICATIONS
# =====================================================

@placement_bp.route("/student/my-applications")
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
        return redirect(url_for("student.dashboard"))

    applications = PlacementApplication.query.filter_by(
        student_id=student.id
    ).order_by(
        PlacementApplication.applied_at.desc()
    ).all()

    placement = StudentPlacement.query.filter_by(
        student_id=student.id
    ).first()

    return render_template(
        "placement/my_applications.html",
        applications=applications,
        placement=placement
    )


# =====================================================
# STUDENT: VIEW PUBLISHED PLACEMENT RESULTS
# =====================================================

@placement_bp.route("/student/results")
@login_required
@role_required("student")
def student_results():

    student = Student.query.filter_by(
        email=current_user.username
    ).first()

    if not student:
        flash(
            "Student profile not found.",
            "danger"
        )
        return redirect(url_for("student.dashboard"))

    # Fetch all published placement results for this student

    placements = StudentPlacement.query.filter_by(
        student_id=student.id,
        result_published=True
    ).order_by(
        StudentPlacement.selected_at.desc()
    ).all()

    return render_template(
        "placement/student_results.html",
        placements=placements
    )
