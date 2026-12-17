from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required

from models.examination import Examination
from models.student import Student

from extensions import db
from utils.decorators import role_required


exam_bp = Blueprint(
    "examination",
    __name__,
    url_prefix="/examinations"
)


# ==========================================
# EXAMINATION LIST
# ==========================================

@exam_bp.route("/")
@login_required
@role_required("admin", "faculty")
def list_examinations():

    examinations = Examination.query.all()

    return render_template(
        "examination/list.html",
        examinations=examinations
    )


# ==========================================
# ADD EXAMINATION
# ==========================================

@exam_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin", "faculty")
def add_examination():

    students = Student.query.all()

    if request.method == "POST":

        try:

            marks = float(
                request.form.get("marks")
            )

            max_marks = float(
                request.form.get("max_marks")
            )

            semester = int(
                request.form.get("semester")
            )

        except (TypeError, ValueError):

            flash(
                "Please enter valid examination details.",
                "danger"
            )

            return redirect(request.url)

        # Marks validation

        if max_marks <= 0:

            flash(
                "Maximum marks must be greater than zero.",
                "danger"
            )

            return redirect(request.url)

        if marks < 0 or marks > max_marks:

            flash(
                "Marks must be between 0 and maximum marks.",
                "danger"
            )

            return redirect(request.url)

        exam = Examination(

            student_id=request.form.get(
                "student_id"
            ),

            subject=request.form.get(
                "subject"
            ),

            marks=marks,

            max_marks=max_marks,

            semester=semester

        )

        db.session.add(exam)

        db.session.commit()

        flash(
            "Examination record added successfully.",
            "success"
        )

        return redirect(
            url_for(
                "examination.list_examinations"
            )
        )

    return render_template(
        "examination/form.html",
        students=students
    )


# ==========================================
# VIEW EXAMINATION
# ==========================================

@exam_bp.route("/<int:id>")
@login_required
@role_required("admin", "faculty")
def view_examination(id):

    exam = Examination.query.get_or_404(id)

    return render_template(
        "examination/view.html",
        exam=exam
    )


# ==========================================
# EDIT EXAMINATION
# ==========================================

@exam_bp.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin", "faculty")
def edit_examination(id):

    exam = Examination.query.get_or_404(id)

    students = Student.query.all()

    if request.method == "POST":

        try:

            marks = float(
                request.form.get("marks")
            )

            max_marks = float(
                request.form.get("max_marks")
            )

            semester = int(
                request.form.get("semester")
            )

        except (TypeError, ValueError):

            flash(
                "Please enter valid examination details.",
                "danger"
            )

            return redirect(request.url)

        # Marks validation

        if max_marks <= 0:

            flash(
                "Maximum marks must be greater than zero.",
                "danger"
            )

            return redirect(request.url)

        if marks < 0 or marks > max_marks:

            flash(
                "Marks must be between 0 and maximum marks.",
                "danger"
            )

            return redirect(request.url)

        exam.student_id = request.form.get(
            "student_id"
        )

        exam.subject = request.form.get(
            "subject"
        )

        exam.marks = marks

        exam.max_marks = max_marks

        exam.semester = semester

        db.session.commit()

        flash(
            "Examination record updated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "examination.view_examination",
                id=exam.id
            )
        )

    return render_template(
        "examination/edit.html",
        exam=exam,
        students=students
    )


# ==========================================
# DELETE EXAMINATION
# ==========================================

@exam_bp.route(
    "/delete/<int:id>",
    methods=["POST"]
)
@login_required
@role_required("admin", "faculty")
def delete_examination(id):

    exam = Examination.query.get_or_404(id)

    subject = exam.subject

    student_name = exam.student.name

    db.session.delete(exam)

    db.session.commit()

    flash(
        f"{subject} examination record for {student_name} deleted successfully.",
        "success"
    )

    return redirect(
        url_for(
            "examination.list_examinations"
        )
    )