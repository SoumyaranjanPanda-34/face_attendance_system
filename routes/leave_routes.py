from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from extensions import db
from models.models import Leave

leave = Blueprint('leave', __name__)

# -------- APPLY LEAVE --------
@leave.route('/apply_leave', methods=['GET', 'POST'])
@login_required
def apply_leave():
    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        reason = request.form.get('reason')

        new_leave = Leave(
            user_id=current_user.id,
            start_date=start_date,
            end_date=end_date,
            reason=reason
        )

        db.session.add(new_leave)
        db.session.commit()

        return "Leave applied successfully"

    return render_template('apply_leave.html')


# -------- VIEW MY LEAVES --------
@leave.route('/my_leaves')
@login_required
def my_leaves():
    leaves = Leave.query.filter_by(user_id=current_user.id).all()
    return render_template('my_leaves.html', leaves=leaves)


# -------- ADMIN VIEW ALL LEAVES --------
@leave.route('/all_leaves')
@login_required
def all_leaves():
    leaves = Leave.query.all()
    return render_template('all_leaves.html', leaves=leaves)


# -------- APPROVE LEAVE --------
from utils.email_sender import send_email
from models.models import User

@leave.route('/approve_leave/<int:id>')
@login_required
def approve_leave(id):
    leave = Leave.query.get(id)
    leave.status = "Approved"

    user = User.query.get(leave.user_id)

    send_email(
        user.email,
        "Leave Approved",
        "Your leave has been approved"
    )

    db.session.commit()
    return redirect(url_for('leave.all_leaves'))


# -------- REJECT LEAVE --------
@leave.route('/reject_leave/<int:id>')
@login_required
def reject_leave(id):
    leave = Leave.query.get(id)
    leave.status = "Rejected"

    user = User.query.get(leave.user_id)

    send_email(
        user.email,
        "Leave Rejected",
        "Your leave has been rejected"
    )

    db.session.commit()
    return redirect(url_for('leave.all_leaves'))