from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user

from models.user import User


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/auth"
)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(
            username=username
        ).first()

        if user and user.check_password(password):

            login_user(user)

            if user.role == "admin":
                return redirect(
                    url_for("admin.dashboard")
                )

            elif user.role == "faculty":
                return redirect(
                    url_for("faculty.dashboard")
                )

            else:
                return redirect(
                    url_for("student.dashboard")
                )

        flash(
            "Invalid username or password.",
            "danger"
        )

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():

    logout_user()

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )