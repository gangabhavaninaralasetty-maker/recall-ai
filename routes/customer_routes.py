
from flask import Blueprint, render_template
from flask_login import login_required, current_user

from extensions import db
from models.ticket import Ticket
from models.message import Message

customer = Blueprint("customer", __name__, url_prefix="/customer")


@customer.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "customer":
        return "Access denied", 403

    total_tickets = Ticket.query.filter_by(
        user_id=current_user.id
    ).count()

    total_conversations = db.session.query(
        db.func.count(db.func.distinct(Message.ticket_id))
    ).filter_by(
        user_id=current_user.id
    ).scalar() or 0

    resolved_issues = Ticket.query.filter_by(
        user_id=current_user.id,
        status="Resolved"
    ).count()

    return render_template(
        "customer/dashboard.html",
        user=current_user,
        total_tickets=total_tickets,
        total_conversations=total_conversations,
        resolved_issues=resolved_issues
    )


@customer.route("/chat")
@login_required
def chat():

    if current_user.role != "customer":
        return "Access denied", 403

    return render_template(
        "customer/chat.html",
        user=current_user
    )
