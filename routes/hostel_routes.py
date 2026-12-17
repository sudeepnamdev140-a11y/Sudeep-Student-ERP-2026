from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required

from models.hostel import HostelRoom
from models.student import Student

from extensions import db
from utils.decorators import role_required


hostel_bp = Blueprint(
    "hostel",
    __name__,
    url_prefix="/hostel"
)


# ==========================================
# HOSTEL ROOM LIST
# ==========================================

@hostel_bp.route("/")
@login_required
@role_required("admin", "faculty")
def list_rooms():

    rooms = HostelRoom.query.all()

    return render_template(
        "hostel/list.html",
        rooms=rooms
    )


# ==========================================
# ADD HOSTEL ROOM
# ==========================================

@hostel_bp.route(
    "/add",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def add_room():

    students = Student.query.all()

    if request.method == "POST":

        room_number = (
            request.form.get("room_number") or ""
        ).strip()

        block = (
            request.form.get("block") or ""
        ).strip()

        student_id = (
            request.form.get("student_id") or ""
        ).strip()

        # ==========================================
        # CAPACITY
        # ==========================================

        try:

            capacity = int(
                request.form.get("capacity")
            )

        except (TypeError, ValueError):

            flash(
                "Please enter a valid room capacity.",
                "danger"
            )

            return redirect(request.url)

        # ==========================================
        # BASIC VALIDATION
        # ==========================================

        if not room_number:

            flash(
                "Room number is required.",
                "danger"
            )

            return redirect(request.url)

        if not block:

            flash(
                "Block is required.",
                "danger"
            )

            return redirect(request.url)

        if capacity <= 0:

            flash(
                "Room capacity must be greater than zero.",
                "danger"
            )

            return redirect(request.url)

        # ==========================================
        # DUPLICATE ROOM CHECK
        # ==========================================

        existing = HostelRoom.query.filter_by(
            room_number=room_number
        ).first()

        if existing:

            flash(
                "Room number already exists.",
                "danger"
            )

            return redirect(request.url)

        # ==========================================
        # STUDENT ALLOCATION
        # ==========================================

        if student_id:

            try:

                student = Student.query.get(
                    int(student_id)
                )

            except (TypeError, ValueError):

                student = None

            if not student:

                flash(
                    "Selected student does not exist.",
                    "danger"
                )

                return redirect(request.url)

            # ==========================================
            # CHECK IF STUDENT IS ALREADY ALLOCATED
            # ==========================================

            existing_allocation = HostelRoom.query.filter_by(
                student_id=student_id
            ).first()

            if existing_allocation:

                flash(
                    f"Student {student.name} is already allocated "
                    f"to room {existing_allocation.room_number} "
                    f"in block {existing_allocation.block}.",
                    "danger"
                )

                return redirect(request.url)

            occupied = 1

        else:

            occupied = 0

        # ==========================================
        # CREATE ROOM
        # ==========================================

        room = HostelRoom(

            room_number=room_number,

            block=block,

            capacity=capacity,

            occupied=occupied,

            student_id=student_id or None

        )

        db.session.add(room)

        db.session.commit()

        flash(
            "Hostel room added successfully.",
            "success"
        )

        return redirect(
            url_for("hostel.list_rooms")
        )

    return render_template(
        "hostel/form.html",
        students=students
    )


# ==========================================
# VIEW HOSTEL ROOM
# ==========================================

@hostel_bp.route(
    "/<int:id>"
)
@login_required
@role_required("admin", "faculty")
def view_room(id):

    room = HostelRoom.query.get_or_404(id)

    return render_template(
        "hostel/view.html",
        room=room
    )


# ==========================================
# EDIT HOSTEL ROOM
# ==========================================

@hostel_bp.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
@login_required
@role_required("admin")
def edit_room(id):

    room = HostelRoom.query.get_or_404(id)

    students = Student.query.all()

    if request.method == "POST":

        room_number = (
            request.form.get("room_number") or ""
        ).strip()

        block = (
            request.form.get("block") or ""
        ).strip()

        student_id = (
            request.form.get("student_id") or ""
        ).strip()

        # ==========================================
        # CAPACITY
        # ==========================================

        try:

            capacity = int(
                request.form.get("capacity")
            )

        except (TypeError, ValueError):

            flash(
                "Please enter a valid room capacity.",
                "danger"
            )

            return redirect(request.url)

        # ==========================================
        # BASIC VALIDATION
        # ==========================================

        if not room_number:

            flash(
                "Room number is required.",
                "danger"
            )

            return redirect(request.url)

        if not block:

            flash(
                "Block is required.",
                "danger"
            )

            return redirect(request.url)

        if capacity <= 0:

            flash(
                "Room capacity must be greater than zero.",
                "danger"
            )

            return redirect(request.url)

        # ==========================================
        # DUPLICATE ROOM CHECK
        # ==========================================

        existing = HostelRoom.query.filter(
            HostelRoom.id != id,
            HostelRoom.room_number == room_number
        ).first()

        if existing:

            flash(
                "Room number already exists.",
                "danger"
            )

            return redirect(request.url)

        # ==========================================
        # STUDENT ALLOCATION
        # ==========================================

        if student_id:

            try:

                student = Student.query.get(
                    int(student_id)
                )

            except (TypeError, ValueError):

                student = None

            if not student:

                flash(
                    "Selected student does not exist.",
                    "danger"
                )

                return redirect(request.url)

            # ==========================================
            # CHECK IF STUDENT IS ALREADY IN ANOTHER ROOM
            # ==========================================

            existing_allocation = HostelRoom.query.filter(
                HostelRoom.student_id == student_id,
                HostelRoom.id != id
            ).first()

            if existing_allocation:

                flash(
                    f"Student {student.name} is already allocated "
                    f"to room {existing_allocation.room_number} "
                    f"in block {existing_allocation.block}.",
                    "danger"
                )

                return redirect(request.url)

            occupied = 1

        else:

            occupied = 0

        # ==========================================
        # UPDATE ROOM
        # ==========================================

        room.room_number = room_number

        room.block = block

        room.capacity = capacity

        room.occupied = occupied

        room.student_id = student_id or None

        db.session.commit()

        flash(
            "Hostel room updated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "hostel.view_room",
                id=room.id
            )
        )

    return render_template(
        "hostel/edit.html",
        room=room,
        students=students
    )


# ==========================================
# DELETE HOSTEL ROOM
# ==========================================

@hostel_bp.route(
    "/delete/<int:id>",
    methods=["POST"]
)
@login_required
@role_required("admin")
def delete_room(id):

    room = HostelRoom.query.get_or_404(id)

    room_number = room.room_number

    db.session.delete(room)

    db.session.commit()

    flash(
        f"Hostel room '{room_number}' deleted successfully.",
        "success"
    )

    return redirect(
        url_for("hostel.list_rooms")
    )