from flask import Blueprint, render_template
from flask_login import login_required, current_user

from models.student import Student
from models.examination import Examination
from models.attendance import Attendance
from models.fee import Fee
from models.hostel import HostelRoom


faculty_bp = Blueprint(
    "faculty",
    __name__,
    url_prefix="/faculty"
)


@faculty_bp.route("/dashboard")
@login_required
def dashboard():

    # ==========================================
    # FACULTY ACCESS CHECK
    # ==========================================

    if current_user.role != "faculty":
        return "Access Denied", 403

    # ==========================================
    # DASHBOARD COUNTS
    # ==========================================

    student_count = Student.query.count()

    attendance_count = Attendance.query.count()

    examination_count = Examination.query.count()

    fee_count = Fee.query.count()

    pending_fee_count = Fee.query.filter_by(
        status="Pending"
    ).count()

    hostel_count = HostelRoom.query.count()

    # ==========================================
    # SEND DATA TO FACULTY DASHBOARD
    # ==========================================

    return render_template(
        "dashboard/faculty_dashboard.html",

        student_count=student_count,

        attendance_count=attendance_count,

        examination_count=examination_count,

        fee_count=fee_count,

        pending_fee_count=pending_fee_count,

        hostel_count=hostel_count
    )