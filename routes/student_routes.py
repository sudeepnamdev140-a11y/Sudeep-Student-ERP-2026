
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required, current_user

from models.user import User
from models.student import Student
from models.department import Department
from models.course import Course
from models.fee import Fee
from models.hostel import HostelRoom
from models.examination import Examination
from models.attendance import Attendance

from extensions import db

from utils.decorators import role_required

from utils.validators import (
    is_valid_email,
    is_valid_phone
)

from utils.helpers import parse_date


student_bp = Blueprint(
    "student",
    __name__,
    url_prefix="/students"
)


# =========================================================
# STUDENT DASHBOARD
# =========================================================

@student_bp.route("/dashboard")
@login_required
@role_required("student")
def dashboard():

    student = Student.query.filter_by(
        email=current_user.username
    ).first()

    examinations = []
    attendance = []
    fees = []

    hostel_room = None

    attendance_percentage = 0

    total_fee_amount = 0
    total_paid_amount = 0
    pending_amount = 0

    if student:

        # Examination Records
        examinations = student.examinations

        # Attendance Records
        attendance = student.attendance

        total_attendance = len(attendance)

        if total_attendance > 0:

            present_count = sum(
                1
                for record in attendance
                if record.status == "Present"
            )

            attendance_percentage = (
                present_count / total_attendance
            ) * 100

        # Fee Records
        fees = student.fees

        if fees:

            total_fee_amount = sum(
                fee.amount or 0
                for fee in fees
            )

            total_paid_amount = sum(
                fee.paid_amount or 0
                for fee in fees
            )

            pending_amount = (
                total_fee_amount
                - total_paid_amount
            )

        # Hostel Room
        hostel_room = HostelRoom.query.filter_by(
            student_id=student.id
        ).first()

    return render_template(
        "dashboard/student_dashboard.html",
        student=student,
        examinations=examinations,
        attendance=attendance,
        fees=fees,
        hostel_room=hostel_room,
        attendance_percentage=attendance_percentage,
        total_fee_amount=total_fee_amount,
        total_paid_amount=total_paid_amount,
        pending_amount=pending_amount
    )


# =========================================================
# VIEW STUDENT
# =========================================================

@student_bp.route("/<int:id>")
@login_required
@role_required("admin", "faculty")
def view_student(id):

    student = Student.query.get_or_404(id)

    return render_template(
        "students/view.html",
        student=student
    )


# =========================================================
# STUDENT LIST
# =========================================================

@student_bp.route("/")
@login_required
@role_required("admin", "faculty")
def list_students():

    search = request.args.get(
        "search",
        ""
    ).strip()

    if search:

        students = Student.query.filter(
            db.or_(
                Student.student_id.ilike(
                    f"%{search}%"
                ),

                Student.name.ilike(
                    f"%{search}%"
                ),

                Student.email.ilike(
                    f"%{search}%"
                )
            )
        ).all()

    else:

        students = Student.query.all()

    return render_template(
        "students/list.html",
        students=students,
        search=search
    )


# =========================================================
# ADD STUDENT + AUTOMATIC LOGIN ACCOUNT
# =========================================================

@student_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def add_student():

    departments = Department.query.all()

    courses = Course.query.all()

    if request.method == "POST":

        student_id = request.form.get(
            "student_id"
        )

        name = request.form.get(
            "name"
        )

        email = (
            request.form.get("email") or ""
        ).strip().lower()

        phone = (
            request.form.get("phone") or ""
        ).strip()

        # -------------------------------------------------
        # VALIDATE EMAIL
        # -------------------------------------------------

        if not is_valid_email(email):

            flash(
                "Invalid email.",
                "danger"
            )

            return redirect(request.url)

        # -------------------------------------------------
        # VALIDATE PHONE
        # -------------------------------------------------

        if not is_valid_phone(phone):

            flash(
                "Invalid phone number.",
                "danger"
            )

            return redirect(request.url)

        # -------------------------------------------------
        # CHECK DUPLICATE STUDENT
        # -------------------------------------------------

        existing = Student.query.filter(
            (Student.student_id == student_id) |
            (Student.email == email)
        ).first()

        if existing:

            flash(
                "Student ID or email already exists.",
                "danger"
            )

            return redirect(request.url)

        # -------------------------------------------------
        # CHECK DUPLICATE LOGIN USERNAME
        # -------------------------------------------------

        existing_user = User.query.filter_by(
            username=email
        ).first()

        if existing_user:

            flash(
                "A login account with this email already exists.",
                "danger"
            )

            return redirect(request.url)

        # -------------------------------------------------
        # INITIAL PASSWORD = CONTACT NUMBER
        # -------------------------------------------------

        temporary_password = phone

        # -------------------------------------------------
        # CREATE STUDENT
        # -------------------------------------------------

        student = Student(

            student_id=student_id,

            name=name,

            email=email,

            phone=phone,

            gender=request.form.get(
                "gender"
            ),

            date_of_birth=parse_date(
                request.form.get(
                    "date_of_birth"
                )
            ),

            address=request.form.get(
                "address"
            ),

            semester=request.form.get(
                "semester"
            ),

            department_id=request.form.get(
                "department_id"
            ),

            course_id=request.form.get(
                "course_id"
            )
        )

        # -------------------------------------------------
        # CREATE STUDENT LOGIN ACCOUNT
        # -------------------------------------------------

        user = User(

            username=email,

            role="student"
        )

        user.set_password(temporary_password)

        # -------------------------------------------------
        # SAVE BOTH RECORDS
        # -------------------------------------------------

        try:

            db.session.add(student)

            db.session.add(user)

            db.session.commit()

            flash(
                "Student added successfully.",
                "success"
            )

            flash(
                f"Student Login Username: {email}",
                "info"
            )

            flash(
                "Initial Password is the student's contact number.",
                "warning"
            )

        except Exception:

            db.session.rollback()

            flash(
                "Unable to create student and login account. Please try again.",
                "danger"
            )

            return redirect(request.url)

        return redirect(
            url_for(
                "student.list_students"
            )
        )

    return render_template(
        "students/form.html",
        departments=departments,
        courses=courses
    )


# =========================================================
# EDIT STUDENT
# =========================================================

@student_bp.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def edit_student(id):

    student = Student.query.get_or_404(id)

    departments = Department.query.all()

    courses = Course.query.all()

    if request.method == "POST":

        student_id = request.form.get(
            "student_id"
        )

        name = request.form.get(
            "name"
        )

        email = (
            request.form.get("email") or ""
        ).strip().lower()

        phone = (
            request.form.get("phone") or ""
        ).strip()

        # -------------------------------------------------
        # VALIDATE EMAIL
        # -------------------------------------------------

        if not is_valid_email(email):

            flash(
                "Invalid email.",
                "danger"
            )

            return redirect(request.url)

        # -------------------------------------------------
        # VALIDATE PHONE
        # -------------------------------------------------

        if not is_valid_phone(phone):

            flash(
                "Invalid phone number.",
                "danger"
            )

            return redirect(request.url)

        # -------------------------------------------------
        # CHECK DUPLICATE STUDENT
        # -------------------------------------------------

        existing = Student.query.filter(
            Student.id != id,
            db.or_(
                Student.student_id == student_id,
                Student.email == email
            )
        ).first()

        if existing:

            flash(
                "Student ID or email already exists.",
                "danger"
            )

            return redirect(request.url)

        # -------------------------------------------------
        # FIND EXISTING LOGIN ACCOUNT
        # -------------------------------------------------

        student_user = User.query.filter_by(
            username=student.email,
            role="student"
        ).first()

        # -------------------------------------------------
        # CHECK DUPLICATE LOGIN USERNAME
        # -------------------------------------------------

        existing_user = User.query.filter(
            User.username == email,
            User.id != (
                student_user.id if student_user else -1
            )
        ).first()

        if existing_user:

            flash(
                "This email is already used by another login account.",
                "danger"
            )

            return redirect(request.url)

        # -------------------------------------------------
        # UPDATE STUDENT DETAILS
        # -------------------------------------------------

        student.student_id = student_id

        student.name = name

        student.email = email

        student.phone = phone

        student.gender = request.form.get(
            "gender"
        )

        student.date_of_birth = parse_date(
            request.form.get(
                "date_of_birth"
            )
        )

        student.address = request.form.get(
            "address"
        )

        student.semester = request.form.get(
            "semester"
        )

        student.department_id = request.form.get(
            "department_id"
        )

        student.course_id = request.form.get(
            "course_id"
        )

        # -------------------------------------------------
        # UPDATE LOGIN USERNAME
        # -------------------------------------------------

        if student_user:

            student_user.username = email

        # -------------------------------------------------
        # SAVE CHANGES
        # -------------------------------------------------

        try:

            db.session.commit()

            flash(
                "Student updated successfully.",
                "success"
            )

        except Exception:

            db.session.rollback()

            flash(
                "Unable to update student details.",
                "danger"
            )

            return redirect(request.url)

        return redirect(
            url_for(
                "student.view_student",
                id=student.id
            )
        )

    return render_template(
        "students/edit.html",
        student=student,
        departments=departments,
        courses=courses
    )


# =========================================================
# DELETE STUDENT
# =========================================================

@student_bp.route(
    "/delete/<int:id>",
    methods=["POST"]
)
@login_required
@role_required("admin")
def delete_student(id):

    student = Student.query.get_or_404(id)

    student_name = student.name
    student_database_id = student.id
    student_email = student.email

    try:

        # -------------------------------------------------
        # DELETE EXAMINATION RECORDS
        # -------------------------------------------------

        db.session.query(Examination).filter(
            Examination.student_id == student_database_id
        ).delete(
            synchronize_session=False
        )

        # -------------------------------------------------
        # DELETE ATTENDANCE RECORDS
        # -------------------------------------------------

        db.session.query(Attendance).filter(
            Attendance.student_id == student_database_id
        ).delete(
            synchronize_session=False
        )

        # -------------------------------------------------
        # DELETE FEE RECORDS
        # -------------------------------------------------

        db.session.query(Fee).filter(
            Fee.student_id == student_database_id
        ).delete(
            synchronize_session=False
        )

        # -------------------------------------------------
        # UNALLOCATE HOSTEL ROOM
        # -------------------------------------------------

        db.session.query(HostelRoom).filter(
            HostelRoom.student_id == student_database_id
        ).update(
            {
                HostelRoom.student_id: None,
                HostelRoom.occupied: 0
            },
            synchronize_session=False
        )

        # -------------------------------------------------
        # DELETE STUDENT LOGIN ACCOUNT
        # -------------------------------------------------

        student_user = User.query.filter_by(
            username=student_email,
            role="student"
        ).first()

        if student_user:

            db.session.delete(student_user)

        # -------------------------------------------------
        # DELETE STUDENT
        # -------------------------------------------------

        db.session.flush()

        db.session.delete(student)

        db.session.commit()

        flash(
            f"Student '{student_name}' and associated login account deleted successfully.",
            "success"
        )

    except Exception as e:

        db.session.rollback()

        flash(
            f"Unable to delete student: {str(e)}",
            "danger"
        )

    return redirect(
        url_for(
            "student.list_students"
        )
    )
