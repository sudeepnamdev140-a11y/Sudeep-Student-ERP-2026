
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required

from extensions import db

from models.course import Course
from models.department import Department

from utils.decorators import role_required


course_bp = Blueprint(
    "course",
    __name__,
    url_prefix="/courses"
)


# ==========================================
# COURSE LIST
# ==========================================

@course_bp.route("/")
@login_required
@role_required("admin")
def list_courses():

    courses = Course.query.order_by(
        Course.department_id,
        Course.name
    ).all()

    return render_template(
        "courses/list.html",
        courses=courses
    )


# ==========================================
# ADD COURSE
# ==========================================

@course_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def add_course():

    departments = Department.query.order_by(
        Department.name
    ).all()

    if request.method == "POST":

        name = (
            request.form.get("name") or ""
        ).strip()

        code = (
            request.form.get("code") or ""
        ).strip().upper()

        duration = request.form.get("duration")

        department_id = request.form.get(
            "department_id"
        )

        if not name or not code or not duration or not department_id:

            flash(
                "Please fill all required fields.",
                "danger"
            )

            return redirect(url_for("course.add_course"))

        try:

            duration = int(duration)
            department_id = int(department_id)

        except ValueError:

            flash(
                "Invalid duration or department.",
                "danger"
            )

            return redirect(url_for("course.add_course"))

        if duration < 1 or duration > 10:

            flash(
                "Duration must be between 1 and 10 years.",
                "danger"
            )

            return redirect(url_for("course.add_course"))

        department = Department.query.get(
            department_id
        )

        if not department:

            flash(
                "Selected department does not exist.",
                "danger"
            )

            return redirect(url_for("course.add_course"))

        existing = Course.query.filter(
            db.or_(
                Course.code == code,
                db.and_(
                    Course.name == name,
                    Course.department_id == department_id
                )
            )
        ).first()

        if existing:

            flash(
                "This course code or course name already exists.",
                "danger"
            )

            return redirect(url_for("course.add_course"))

        course = Course(
            name=name,
            code=code,
            duration=duration,
            department_id=department_id
        )

        try:

            db.session.add(course)
            db.session.commit()

            flash(
                "Course added successfully.",
                "success"
            )

            return redirect(
                url_for("course.list_courses")
            )

        except Exception:

            db.session.rollback()

            flash(
                "Unable to add course.",
                "danger"
            )

            return redirect(url_for("course.add_course"))

    return render_template(
        "courses/add.html",
        departments=departments
    )


# ==========================================
# EDIT COURSE
# ==========================================

@course_bp.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def edit_course(id):

    course = Course.query.get_or_404(id)

    departments = Department.query.order_by(
        Department.name
    ).all()

    if request.method == "POST":

        name = (
            request.form.get("name") or ""
        ).strip()

        code = (
            request.form.get("code") or ""
        ).strip().upper()

        duration = request.form.get("duration")

        department_id = request.form.get(
            "department_id"
        )

        try:

            duration = int(duration)
            department_id = int(department_id)

        except (ValueError, TypeError):

            flash(
                "Invalid duration or department.",
                "danger"
            )

            return redirect(
                url_for("course.edit_course", id=id)
            )

        if not name or not code:

            flash(
                "Course name and code are required.",
                "danger"
            )

            return redirect(
                url_for("course.edit_course", id=id)
            )

        if duration < 1 or duration > 10:

            flash(
                "Duration must be between 1 and 10 years.",
                "danger"
            )

            return redirect(
                url_for("course.edit_course", id=id)
            )

        department = Department.query.get(
            department_id
        )

        if not department:

            flash(
                "Selected department does not exist.",
                "danger"
            )

            return redirect(
                url_for("course.edit_course", id=id)
            )

        existing = Course.query.filter(
            Course.id != id,
            db.or_(
                Course.code == code,
                db.and_(
                    Course.name == name,
                    Course.department_id == department_id
                )
            )
        ).first()

        if existing:

            flash(
                "Another course already uses this code or name in the department.",
                "danger"
            )

            return redirect(
                url_for("course.edit_course", id=id)
            )

        course.name = name
        course.code = code
        course.duration = duration
        course.department_id = department_id

        try:

            db.session.commit()

            flash(
                "Course updated successfully.",
                "success"
            )

            return redirect(
                url_for("course.list_courses")
            )

        except Exception:

            db.session.rollback()

            flash(
                "Unable to update course.",
                "danger"
            )

            return redirect(
                url_for("course.edit_course", id=id)
            )

    return render_template(
        "courses/edit.html",
        course=course,
        departments=departments
    )


# ==========================================
# DELETE COURSE
# ==========================================

@course_bp.route(
    "/delete/<int:id>",
    methods=["POST"]
)
@login_required
@role_required("admin")
def delete_course(id):

    course = Course.query.get_or_404(id)

    assigned_students = course.students

    if assigned_students:

        flash(
            "Cannot delete this course because students are assigned to it.",
            "danger"
        )

        return redirect(
            url_for("course.list_courses")
        )

    try:

        db.session.delete(course)
        db.session.commit()

        flash(
            "Course deleted successfully.",
            "success"
        )

    except Exception:

        db.session.rollback()

        flash(
            "Unable to delete course.",
            "danger"
        )

    return redirect(
        url_for("course.list_courses")
    )
