
from flask import Flask, redirect, url_for
from flask_login import current_user

from config import Config
from extensions import db, login_manager

# ==========================================
# MODELS
# ==========================================

from models.user import User

# ==========================================
# AUTHENTICATION AND DASHBOARD ROUTES
# ==========================================

from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.student_routes import student_bp
from routes.faculty_routes import faculty_bp

# ==========================================
# ACADEMIC MANAGEMENT ROUTES
# ==========================================

from routes.admission_routes import admission_bp
from routes.course_routes import course_bp
from routes.fee_routes import fee_bp
from routes.hostel_routes import hostel_bp
from routes.examination_routes import exam_bp
from routes.attendance_routes import attendance_bp
from routes.timetable_routes import timetable_bp

# ==========================================
# PLACEMENT MANAGEMENT
# ==========================================

from routes.placement_routes import placement_bp

# ==========================================
# SCHOLARSHIP MANAGEMENT
# ==========================================

from routes.scholarship_routes import scholarship_bp

# ==========================================
# COMPLAINT MANAGEMENT
# ==========================================

from routes.complaint_routes import complaint_bp

# ==========================================
# AI CHATBOT
# ==========================================

from routes.chatbot_routes import chatbot_bp


def create_app():

    app = Flask(__name__)

    # Load configuration
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # ======================================
    # REGISTER BLUEPRINTS
    # ======================================

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(faculty_bp)

    # Academic Management
    app.register_blueprint(admission_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(fee_bp)
    app.register_blueprint(hostel_bp)
    app.register_blueprint(exam_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(timetable_bp)

    # Other Modules
    app.register_blueprint(placement_bp)
    app.register_blueprint(scholarship_bp)
    app.register_blueprint(complaint_bp)
    app.register_blueprint(chatbot_bp)

    # ======================================
    # FLASK LOGIN USER LOADER
    # ======================================

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ======================================
    # HOME PAGE
    # ======================================

    @app.route("/")
    def index():

        if current_user.is_authenticated:

            if current_user.role == "admin":
                return redirect(url_for("admin.dashboard"))

            elif current_user.role == "faculty":
                return redirect(url_for("faculty.dashboard"))

            else:
                return redirect(url_for("student.dashboard"))

        return redirect(url_for("auth.login"))

    # ======================================
    # CREATE DATABASE TABLES
    # ======================================

    with app.app_context():

        db.create_all()

        create_default_users()

    return app


# ==========================================
# CREATE DEFAULT USERS
# ==========================================

def create_default_users():

    # Don't create users again if they already exist
    if User.query.count() > 0:
        return

    # Admin account
    admin = User(
        username="admin",
        role="admin"
    )
    admin.set_password("admin123")

    # Faculty account
    faculty = User(
        username="faculty",
        role="faculty"
    )
    faculty.set_password("faculty123")

    # Student account
    student = User(
        username="student@example.com",
        role="student"
    )
    student.set_password("student123")

    db.session.add_all([
        admin,
        faculty,
        student
    ])

    db.session.commit()


# ==========================================
# CREATE FLASK APPLICATION
# ==========================================

app = create_app()


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
