
from datetime import datetime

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

from models.timetable import Timetable
from models.faculty import Faculty
from models.department import Department


timetable_bp = Blueprint(
    "timetable",
    __name__,
    url_prefix="/timetable"
)


DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday"
]


# ==========================================
# HELPER: GET FORM DATA
# ==========================================

def get_form_data():

    return (
        Faculty.query.order_by(Faculty.name).all(),
        Department.query.order_by(Department.name).all()
    )


# ==========================================
# HELPER: CHECK FACULTY TIME OVERLAP
# ==========================================

def check_overlap(
    faculty_id,
    day,
    start_time,
    end_time,
    exclude_id=None
):

    query = Timetable.query.filter(
        Timetable.faculty_id == faculty_id,
        Timetable.day == day,
        Timetable.start_time < end_time,
        Timetable.end_time > start_time
    )

    if exclude_id is not None:
        query = query.filter(
            Timetable.id != exclude_id
        )

    return query.first()


# ==========================================
# HELPER: PROCESS TIMETABLE FORM
# ==========================================

def process_timetable_form(timetable=None):

    faculties, departments = get_form_data()

    faculty_id = request.form.get("faculty_id", type=int)
    department_id = request.form.get("department_id", type=int)
    subject = request.form.get("subject", "").strip()
    semester = request.form.get("semester", type=int)
    day = request.form.get("day", "")
    start_value = request.form.get("start_time", "")
    end_value = request.form.get("end_time", "")
    classroom = request.form.get("classroom", "").strip()

    if not all([
        faculty_id,
        department_id,
        subject,
        semester,
        day,
        start_value,
        end_value,
        classroom
    ]):
        flash("Please fill all timetable fields.", "danger")

        return render_template(
            "timetable/form.html",
            faculties=faculties,
            departments=departments,
            days=DAYS,
            timetable=timetable
        )

    if day not in DAYS:
        flash("Please select a valid day.", "danger")

        return render_template(
            "timetable/form.html",
            faculties=faculties,
            departments=departments,
            days=DAYS,
            timetable=timetable
        )

    if semester < 1 or semester > 8:
        flash("Semester must be between 1 and 8.", "danger")

        return render_template(
            "timetable/form.html",
            faculties=faculties,
            departments=departments,
            days=DAYS,
            timetable=timetable
        )

    faculty = db.session.get(Faculty, faculty_id)
    department = db.session.get(Department, department_id)

    if not faculty or not department:
        flash("Invalid faculty or department.", "danger")

        return render_template(
            "timetable/form.html",
            faculties=faculties,
            departments=departments,
            days=DAYS,
            timetable=timetable
        )

    if faculty.department_id != department_id:
        flash(
            "Selected department does not match the faculty department.",
            "danger"
        )

        return render_template(
            "timetable/form.html",
            faculties=faculties,
            departments=departments,
            days=DAYS,
            timetable=timetable
        )

    try:

        start_time = datetime.strptime(
            start_value, "%H:%M"
        ).time()

        end_time = datetime.strptime(
            end_value, "%H:%M"
        ).time()

    except ValueError:

        flash("Invalid time format.", "danger")

        return render_template(
            "timetable/form.html",
            faculties=faculties,
            departments=departments,
            days=DAYS,
            timetable=timetable
        )

    if start_time >= end_time:

        flash(
            "End time must be after start time.",
            "danger"
        )

        return render_template(
            "timetable/form.html",
            faculties=faculties,
            departments=departments,
            days=DAYS,
            timetable=timetable
        )

    # CHECK OVERLAPPING CLASSES

    overlapping = check_overlap(
        faculty_id,
        day,
        start_time,
        end_time,
        exclude_id=timetable.id if timetable else None
    )

    if overlapping:

        flash(
            "This faculty member already has a class during this time.",
            "danger"
        )

        return render_template(
            "timetable/form.html",
            faculties=faculties,
            departments=departments,
            days=DAYS,
            timetable=timetable
        )

    # CREATE OR UPDATE ENTRY

    if timetable is None:

        timetable = Timetable()

        db.session.add(timetable)

    timetable.faculty_id = faculty_id
    timetable.department_id = department_id
    timetable.subject = subject
    timetable.semester = semester
    timetable.day = day
    timetable.start_time = start_time
    timetable.end_time = end_time
    timetable.classroom = classroom

    db.session.commit()

    if timetable.id:
        flash(
            "Timetable saved successfully.",
            "success"
        )

    return redirect(
        url_for("timetable.list_timetables")
    )


# ==========================================
# ADMIN TIMETABLE LIST
# ==========================================

@timetable_bp.route("/")
@login_required
def list_timetables():

    if current_user.role != "admin":
        return "Access Denied", 403

    timetables = Timetable.query.all()

    timetables.sort(
        key=lambda entry: (
            DAYS.index(entry.day)
            if entry.day in DAYS else 99,
            entry.start_time
        )
    )

    return render_template(
        "timetable/list.html",
        timetables=timetables
    )


# ==========================================
# ADD TIMETABLE
# ==========================================

@timetable_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_timetable():

    if current_user.role != "admin":
        return "Access Denied", 403

    if request.method == "POST":

        return process_timetable_form()

    faculties, departments = get_form_data()

    return render_template(
        "timetable/form.html",
        faculties=faculties,
        departments=departments,
        days=DAYS,
        timetable=None
    )


# ==========================================
# EDIT TIMETABLE
# ==========================================

@timetable_bp.route(
    "/edit/<int:timetable_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_timetable(timetable_id):

    if current_user.role != "admin":
        return "Access Denied", 403

    timetable = db.session.get(
        Timetable,
        timetable_id
    )

    if not timetable:
        flash(
            "Timetable entry not found.",
            "danger"
        )

        return redirect(
            url_for("timetable.list_timetables")
        )

    if request.method == "POST":

        return process_timetable_form(timetable)

    faculties, departments = get_form_data()

    return render_template(
        "timetable/form.html",
        faculties=faculties,
        departments=departments,
        days=DAYS,
        timetable=timetable
    )


# ==========================================
# DELETE TIMETABLE
# ==========================================

@timetable_bp.route(
    "/delete/<int:timetable_id>",
    methods=["POST"]
)
@login_required
def delete_timetable(timetable_id):

    if current_user.role != "admin":
        return "Access Denied", 403

    timetable = db.session.get(
        Timetable,
        timetable_id
    )

    if not timetable:

        flash(
            "Timetable entry not found.",
            "danger"
        )

        return redirect(
            url_for("timetable.list_timetables")
        )

    db.session.delete(timetable)
    db.session.commit()

    flash(
        "Timetable entry deleted successfully.",
        "success"
    )

    return redirect(
        url_for("timetable.list_timetables")
    )


# ==========================================
# FACULTY PERSONAL TIMETABLE
# ==========================================

@timetable_bp.route("/my-timetable")
@login_required
def my_timetable():

    if current_user.role != "faculty":
        return "Access Denied", 403

    faculty = Faculty.query.filter_by(
        user_id=current_user.id
    ).first()

    if not faculty:
        return "Faculty profile not found.", 404

    timetable_entries = Timetable.query.filter_by(
        faculty_id=faculty.id
    ).all()

    timetable_entries.sort(
        key=lambda entry: (
            DAYS.index(entry.day)
            if entry.day in DAYS else 99,
            entry.start_time
        )
    )

    return render_template(
        "timetable/my_timetable.html",
        faculty=faculty,
        timetables=timetable_entries,
        days=DAYS
    )
