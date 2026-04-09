from flask import Flask, render_template
from config import Config
from extensions import db, login_manager

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        from models.models import User
        return User.query.get(int(user_id))

    from models.models import User
    from routes.auth_routes import auth

    app.register_blueprint(auth)

    @app.route('/')
    def home():
        return "🚀 Face Attendance System Running"

    # from flask_login import login_required, current_user
    #
    # @app.route('/dashboard')
    # @login_required
    # def dashboard():
    #     return f"Welcome {current_user.name} 🎉"

    from routes.leave_routes import leave
    app.register_blueprint(leave)

    from flask_login import login_required
    from models.models import User, Attendance, Leave

    @app.route('/dashboard')
    @login_required
    def dashboard():
        total_users = User.query.count()
        total_attendance = Attendance.query.count()
        total_leaves = Leave.query.count()

        return render_template(
            'dashboard.html',
            users=total_users,
            attendance=total_attendance,
            leaves=total_leaves
        )

    @app.route('/reports')
    @login_required
    def reports():
        attendance_data = Attendance.query.all()
        leave_data = Leave.query.all()

        return render_template(
            'reports.html',
            attendance=attendance_data,
            leaves=leave_data
        )

    return app


if __name__ == "__main__":
    app = create_app()

    with app.app_context():
        db.create_all()

    app.run(host="0.0.0.0", port=10000)