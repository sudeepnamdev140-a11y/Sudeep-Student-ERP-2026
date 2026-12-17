
import os
import uuid

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app,
    send_from_directory,
    abort
)

from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from extensions import db

from models.complaint import Complaint
from models.student import Student
from models.faculty import Faculty


complaint_bp = Blueprint(
    "complaint",
    __name__,
    url_prefix="/complaints"
)


# ==========================================
# COMPLAINT CATEGORIES
# ==========================================

CATEGORIES = [
    "Missing ID Card",
    "ID Card Replacement",
    "Academic Complaint",
    "Faculty Complaint",
    "Classroom Problem",
    "Library Problem",
    "Hostel Problem",
    "Fee Related Problem",
    "Other"
]


# ==========================================
# FILE UPLOAD SETTINGS
# ==========================================

ALLOWED_EXTENSIONS = {
    "pdf",
    "jpg",
    "jpeg",
    "png"
}

MAX_FILE_SIZE = 5 * 1024 * 1024


def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# ==========================================
# GET UPLOAD FOLDER
# ==========================================

def get_upload_folder():

    upload_folder = os.path.join(
        current_app.instance_path,
        "complaint_uploads"
    )

    os.makedirs(
        upload_folder,
        exist_ok=True
    )

    return upload_folder


# ==========================================
# GET LOGGED-IN STUDENT
# ==========================================

def get_logged_in_student():

    return Student.query.filter_by(
        email=current_user.username
    ).first()


# ==========================================
# STUDENT: SUBMIT COMPLAINT
# ==========================================

@complaint_bp.route("/submit", methods=["GET", "POST"])
@login_required
def submit_complaint():

    if current_user.role != "student":
        return "Access Denied", 403

    student = get_logged_in_student()

    if not student:
        return "Student profile not found. Check your login username and student email.", 404

    faculties = Faculty.query.order_by(
        Faculty.name.asc()
    ).all()

    if request.method == "POST":

        category = request.form.get(
            "category", ""
        ).strip()

        subject = request.form.get(
            "subject", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        faculty_id = request.form.get(
            "faculty_id", ""
        ).strip()

        attachment = request.files.get(
            "attachment"
        )

        # VALIDATE REQUIRED FIELDS

        if (
            category not in CATEGORIES
            or not subject
            or not description
        ):

            flash(
                "Please fill all required fields correctly.",
                "danger"
            )

            return render_template(
                "complaint/submit.html",
                categories=CATEGORIES,
                faculties=faculties
            )

        # VALIDATE FACULTY

        selected_faculty = None

        if faculty_id:

            try:
                faculty_id = int(faculty_id)

            except ValueError:

                flash(
                    "Invalid faculty selected.",
                    "danger"
                )

                return render_template(
                    "complaint/submit.html",
                    categories=CATEGORIES,
                    faculties=faculties
                )

            selected_faculty = db.session.get(
                Faculty,
                faculty_id
            )

            if not selected_faculty:

                flash(
                    "Invalid faculty selected.",
                    "danger"
                )

                return render_template(
                    "complaint/submit.html",
                    categories=CATEGORIES,
                    faculties=faculties
                )

        # VALIDATE AND SAVE ATTACHMENT

        saved_filename = None

        if attachment and attachment.filename:

            if not allowed_file(attachment.filename):

                flash(
                    "Only PDF, JPG, JPEG and PNG files are allowed.",
                    "danger"
                )

                return render_template(
                    "complaint/submit.html",
                    categories=CATEGORIES,
                    faculties=faculties
                )

            file_content = attachment.stream.read(
                MAX_FILE_SIZE + 1
            )

            if len(file_content) > MAX_FILE_SIZE:

                flash(
                    "File size must not exceed 5 MB.",
                    "danger"
                )

                return render_template(
                    "complaint/submit.html",
                    categories=CATEGORIES,
                    faculties=faculties
                )

            attachment.stream.seek(0)

            original_filename = secure_filename(
                attachment.filename
            )

            extension = os.path.splitext(
                original_filename
            )[1].lower()

            saved_filename = (
                uuid.uuid4().hex + extension
            )

            upload_folder = get_upload_folder()

            file_path = os.path.join(
                upload_folder,
                saved_filename
            )

            attachment.save(file_path)

        # CREATE COMPLAINT

        complaint = Complaint(
            student_id=student.id,
            faculty_id=(
                selected_faculty.id
                if selected_faculty
                else None
            ),
            category=category,
            subject=subject,
            description=description,
            attachment=saved_filename
        )

        db.session.add(complaint)
        db.session.commit()

        flash(
            "Your complaint/application has been submitted successfully.",
            "success"
        )

        return redirect(
            url_for("complaint.my_complaints")
        )

    return render_template(
        "complaint/submit.html",
        categories=CATEGORIES,
        faculties=faculties
    )


# ==========================================
# STUDENT: VIEW OWN COMPLAINTS
# ==========================================

@complaint_bp.route("/my-complaints")
@login_required
def my_complaints():

    if current_user.role != "student":
        return "Access Denied", 403

    student = get_logged_in_student()

    if not student:
        return "Student profile not found.", 404

    complaints = Complaint.query.filter_by(
        student_id=student.id
    ).order_by(
        Complaint.created_at.desc()
    ).all()

    return render_template(
        "complaint/my_complaints.html",
        complaints=complaints
    )


# ==========================================
# FACULTY: VIEW ASSIGNED COMPLAINTS
# ==========================================

@complaint_bp.route("/faculty")
@login_required
def faculty_complaints():

    if current_user.role != "faculty":
        return "Access Denied", 403

    faculty = Faculty.query.filter_by(
        user_id=current_user.id
    ).first()

    if not faculty:
        return "Faculty profile not found.", 404

    complaints = Complaint.query.filter_by(
        faculty_id=faculty.id
    ).order_by(
        Complaint.created_at.desc()
    ).all()

    return render_template(
        "complaint/faculty_complaints.html",
        complaints=complaints
    )


# ==========================================
# FACULTY: UPDATE COMPLAINT
# ==========================================

@complaint_bp.route(
    "/faculty/update/<int:complaint_id>",
    methods=["POST"]
)
@login_required
def update_complaint(complaint_id):

    if current_user.role != "faculty":
        return "Access Denied", 403

    faculty = Faculty.query.filter_by(
        user_id=current_user.id
    ).first()

    if not faculty:
        return "Faculty profile not found.", 404

    complaint = Complaint.query.filter_by(
        id=complaint_id,
        faculty_id=faculty.id
    ).first_or_404()

    status = request.form.get("status")

    allowed_statuses = [
        "In Progress",
        "Resolved",
        "Rejected"
    ]

    if status not in allowed_statuses:

        flash(
            "Invalid complaint status.",
            "danger"
        )

        return redirect(
            url_for("complaint.faculty_complaints")
        )

    complaint.status = status

    complaint.faculty_response = request.form.get(
        "faculty_response", ""
    ).strip()

    db.session.commit()

    flash(
        "Complaint updated successfully.",
        "success"
    )

    return redirect(
        url_for("complaint.faculty_complaints")
    )


# ==========================================
# ADMIN: VIEW ALL COMPLAINTS
# ==========================================

@complaint_bp.route("/admin")
@login_required
def admin_complaints():

    if current_user.role != "admin":
        return "Access Denied", 403

    complaints = Complaint.query.order_by(
        Complaint.created_at.desc()
    ).all()

    faculties = Faculty.query.order_by(
        Faculty.name.asc()
    ).all()

    return render_template(
        "complaint/admin_complaints.html",
        complaints=complaints,
        faculties=faculties
    )


# ==========================================
# ADMIN: ASSIGN COMPLAINT TO FACULTY
# ==========================================

@complaint_bp.route(
    "/admin/assign/<int:complaint_id>",
    methods=["POST"]
)
@login_required
def assign_complaint(complaint_id):

    if current_user.role != "admin":
        return "Access Denied", 403

    complaint = Complaint.query.get_or_404(
        complaint_id
    )

    faculty_id = request.form.get(
        "faculty_id", ""
    ).strip()

    if not faculty_id:

        flash(
            "Please select a faculty member.",
            "danger"
        )

        return redirect(
            url_for("complaint.admin_complaints")
        )

    try:
        faculty_id = int(faculty_id)

    except ValueError:

        flash(
            "Invalid faculty selected.",
            "danger"
        )

        return redirect(
            url_for("complaint.admin_complaints")
        )

    faculty = db.session.get(
        Faculty,
        faculty_id
    )

    if not faculty:

        flash(
            "Invalid faculty selected.",
            "danger"
        )

        return redirect(
            url_for("complaint.admin_complaints")
        )

    complaint.faculty_id = faculty.id
    complaint.status = "Assigned"

    db.session.commit()

    flash(
        "Complaint assigned successfully.",
        "success"
    )

    return redirect(
        url_for("complaint.admin_complaints")
    )


# ==========================================
# SECURE: VIEW COMPLAINT ATTACHMENT
# ==========================================

@complaint_bp.route(
    "/attachment/<int:complaint_id>"
)
@login_required
def view_attachment(complaint_id):

    complaint = Complaint.query.get_or_404(
        complaint_id
    )

    # ADMIN CAN VIEW ALL ATTACHMENTS

    if current_user.role == "admin":
        pass

    # STUDENT CAN VIEW ONLY OWN ATTACHMENTS

    elif current_user.role == "student":

        student = get_logged_in_student()

        if (
            not student
            or complaint.student_id != student.id
        ):
            abort(403)

    # FACULTY CAN VIEW ONLY ASSIGNED COMPLAINTS

    elif current_user.role == "faculty":

        faculty = Faculty.query.filter_by(
            user_id=current_user.id
        ).first()

        if (
            not faculty
            or complaint.faculty_id != faculty.id
        ):
            abort(403)

    else:
        abort(403)

    if not complaint.attachment:
        abort(404)

    return send_from_directory(
        get_upload_folder(),
        complaint.attachment
    )
