from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required

from models.attendance import Attendance
from models.student import Student

from extensions import db
from utils.decorators import role_required
from utils.helpers import parse_date


attendance_bp = Blueprint(
    "attendance",
    __name__,
    url_prefix="/attendance"
)


# ==========================================
# ATTENDANCE LIST
# ==========================================

@attendance_bp.route("/")
@login_required
@role_required("admin", "faculty")
def list_attendance():

    attendance = Attendance.query.all()

    return render_template(
        "attendance/list.html",
        attendance=attendance
    )


# ==========================================
# ADD ATTENDANCE
# ==========================================

@attendance_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin", "faculty")
def add_attendance():

    students = Student.query.all()

    if request.method == "POST":

        student_id = request.form.get(
            "student_id"
        )

        attendance_date = parse_date(
            request.form.get("date")
        )

        status = request.form.get(
            "status"
        )

        remarks = request.form.get(
            "remarks"
        )

        if not attendance_date:

            flash(
                "Please select a valid date.",
                "danger"
            )

            return redirect(request.url)

        if status not in ["Present", "Absent"]:

            flash(
                "Please select a valid attendance status.",
                "danger"
            )

            return redirect(request.url)

        existing = Attendance.query.filter_by(
            student_id=student_id,
            date=attendance_date
        ).first()

        if existing:

            flash(
                "Attendance for this student on this date already exists.",
                "danger"
            )

            return redirect(request.url)

        attendance = Attendance(

            student_id=student_id,

            date=attendance_date,

            status=status,

            remarks=remarks

        )

        db.session.add(attendance)

        db.session.commit()

        flash(
            "Attendance added successfully.",
            "success"
        )

        return redirect(
            url_for(
                "attendance.list_attendance"
            )
        )

    return render_template(
        "attendance/form.html",
        students=students
    )


# ==========================================
# VIEW ATTENDANCE
# ==========================================

@attendance_bp.route("/<int:id>")
@login_required
@role_required("admin", "faculty")
def view_attendance(id):

    attendance = Attendance.query.get_or_404(id)

    return render_template(
        "attendance/view.html",
        attendance=attendance
    )


# ==========================================
# EDIT ATTENDANCE
# ==========================================

@attendance_bp.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin", "faculty")
def edit_attendance(id):

    attendance = Attendance.query.get_or_404(id)

    students = Student.query.all()

    if request.method == "POST":

        student_id = request.form.get(
            "student_id"
        )

        attendance_date = parse_date(
            request.form.get("date")
        )

        status = request.form.get(
            "status"
        )

        remarks = request.form.get(
            "remarks"
        )

        if not attendance_date:

            flash(
                "Please select a valid date.",
                "danger"
            )

            return redirect(request.url)

        if status not in ["Present", "Absent"]:

            flash(
                "Please select a valid attendance status.",
                "danger"
            )

            return redirect(request.url)

        existing = Attendance.query.filter(
            Attendance.id != id,
            Attendance.student_id == student_id,
            Attendance.date == attendance_date
        ).first()

        if existing:

            flash(
                "Attendance for this student on this date already exists.",
                "danger"
            )

            return redirect(request.url)

        attendance.student_id = student_id

        attendance.date = attendance_date

        attendance.status = status

        attendance.remarks = remarks

        db.session.commit()

        flash(
            "Attendance updated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "attendance.view_attendance",
                id=attendance.id
            )
        )

    return render_template(
        "attendance/edit.html",
        attendance=attendance,
        students=students
    )


# ==========================================
# DELETE ATTENDANCE
# ==========================================

@attendance_bp.route(
    "/delete/<int:id>",
    methods=["POST"]
)
@login_required
@role_required("admin", "faculty")
def delete_attendance(id):

    attendance = Attendance.query.get_or_404(id)

    student_name = attendance.student.name

    db.session.delete(attendance)

    db.session.commit()

    flash(
        f"Attendance for {student_name} deleted successfully.",
        "success"
    )

    return redirect(
        url_for(
            "attendance.list_attendance"
        )
    )