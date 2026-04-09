from flask import Blueprint, render_template, request, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required
from extensions import db
from models.models import User

auth = Blueprint('auth', __name__)

# -------- REGISTER PAGE --------
@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = generate_password_hash(request.form.get('password'))

        user = User.query.filter_by(email=email).first()
        if user:
            return "User already exists"

        new_user = User(name=name, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('auth.login'))

    return render_template('register.html')


# -------- LOGIN PAGE --------
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))

        return "Invalid credentials"

    return render_template('login.html')


# -------- LOGOUT --------
@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))


from flask_login import login_required, current_user
from face_module.insightface_capture import capture_face_embedding

# -------- FACE ENROLLMENT --------
@auth.route('/enroll_face')
@login_required
def enroll_face():
    embedding = capture_face_embedding()

    if embedding is None:
        return "Face capture failed"

    user = User.query.get(current_user.id)
    user.face_embedding = embedding

    db.session.commit()

    return "Face enrolled successfully (InsightFace)"


from face_module.recognize_faces import recognize_and_mark

# -------- START ATTENDANCE --------
@auth.route('/start_attendance')
@login_required
def start_attendance():
    recognize_and_mark()
    return "Attendance session ended"