
from flask import Blueprint, render_template
from flask_login import login_required, current_user

from models.student import Student
from models.admission import Admission
from models.fee import Fee
from models.attendance import Attendance
from models.hostel import HostelRoom
from models.examination import Examination
from models.faculty import Faculty


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@admin_bp.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "admin":
        return "Access Denied", 403

    # DASHBOARD COUNTS

    student_count = Student.query.count()
    admission_count = Admission.query.count()
    fee_count = Fee.query.count()

    pending_fee_count = Fee.query.filter_by(
        status="Pending"
    ).count()

    attendance_count = Attendance.query.count()
    examination_count = Examination.query.count()
    hostel_count = HostelRoom.query.count()
    faculty_count = Faculty.query.count()

    allocated_student_count = HostelRoom.query.filter(
        HostelRoom.student_id.isnot(None)
    ).count()

    # FEE SUMMARY

    fees = Fee.query.all()

    total_fee_amount = sum(
        fee.amount or 0 for fee in fees
    )

    total_paid_amount = sum(
        fee.paid_amount or 0 for fee in fees
    )

    pending_fee_amount = (
        total_fee_amount - total_paid_amount
    )

    # ATTENDANCE SUMMARY

    attendance_records = Attendance.query.all()

    present_count = sum(
        1 for record in attendance_records
        if record.status == "Present"
    )

    absent_count = sum(
        1 for record in attendance_records
        if record.status == "Absent"
    )

    total_attendance_records = len(attendance_records)

    if total_attendance_records > 0:
        overall_attendance_percentage = (
            present_count / total_attendance_records
        ) * 100
    else:
        overall_attendance_percentage = 0

    # EXAMINATION SUMMARY

    examination_records = Examination.query.all()

    examination_percentages = [
        exam.percentage
        for exam in examination_records
        if exam.percentage is not None
    ]

    examination_marks = [
        exam.marks
        for exam in examination_records
        if exam.marks is not None
    ]

    total_examination_records = len(examination_records)

    if examination_percentages:
        average_examination_percentage = (
            sum(examination_percentages)
            / len(examination_percentages)
        )
    else:
        average_examination_percentage = 0

    if examination_marks:
        highest_marks = max(examination_marks)
        lowest_marks = min(examination_marks)
    else:
        highest_marks = 0
        lowest_marks = 0

    # STUDENT-WISE PERFORMANCE

    students = Student.query.all()
    student_performance = []

    for student in students:

        student_exams = Examination.query.filter_by(
            student_id=student.id
        ).all()

        total_exams = len(student_exams)

        percentages = [
            exam.percentage
            for exam in student_exams
            if exam.percentage is not None
        ]

        marks = [
            exam.marks
            for exam in student_exams
            if exam.marks is not None
        ]

        if percentages:
            average_percentage = (
                sum(percentages) / len(percentages)
            )
        else:
            average_percentage = 0

        if marks:
            highest_student_marks = max(marks)
        else:
            highest_student_marks = 0

        if average_percentage >= 90:
            grade = "A+"
        elif average_percentage >= 80:
            grade = "A"
        elif average_percentage >= 70:
            grade = "B"
        elif average_percentage >= 60:
            grade = "C"
        elif average_percentage >= 50:
            grade = "D"
        elif total_exams > 0:
            grade = "F"
        else:
            grade = "N/A"

        student_performance.append({
            "student_id": student.student_id,
            "student_name": student.name,
            "total_exams": total_exams,
            "average_percentage": average_percentage,
            "highest_marks": highest_student_marks,
            "grade": grade
        })

    student_performance.sort(
        key=lambda x: x["average_percentage"],
        reverse=True
    )

    # SEND DATA TO ADMIN DASHBOARD

    return render_template(
        "dashboard/admin_dashboard.html",

        student_count=student_count,
        admission_count=admission_count,
        fee_count=fee_count,
        pending_fee_count=pending_fee_count,
        attendance_count=attendance_count,
        examination_count=examination_count,
        hostel_count=hostel_count,
        allocated_student_count=allocated_student_count,
        faculty_count=faculty_count,

        total_fee_amount=total_fee_amount,
        total_paid_amount=total_paid_amount,
        pending_fee_amount=pending_fee_amount,

        present_count=present_count,
        absent_count=absent_count,
        total_attendance_records=total_attendance_records,
        overall_attendance_percentage=overall_attendance_percentage,

        total_examination_records=total_examination_records,
        average_examination_percentage=average_examination_percentage,
        highest_marks=highest_marks,
        lowest_marks=lowest_marks,

        student_performance=student_performance
    )


# ==========================================
# FACULTY MANAGEMENT
# ==========================================

@admin_bp.route("/faculties")
@login_required
def faculty_list():

    if current_user.role != "admin":
        return "Access Denied", 403

    faculties = Faculty.query.order_by(
        Faculty.name.asc()
    ).all()

    return render_template(
        "faculty/list.html",
        faculties=faculties
    )
