
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request
)

from flask_login import login_required, current_user
from sqlalchemy import func, or_

from extensions import db
from models.user import User
from models.ticket import Ticket
from models.message import Message
from models.feedback import Feedback


# --------------------------------------------------
# ADMIN BLUEPRINT
# --------------------------------------------------

admin = Blueprint("admin", __name__, url_prefix="/admin")


# --------------------------------------------------
# ADMIN ACCESS CONTROL
# --------------------------------------------------

def admin_required():

    if not current_user.is_authenticated:
        return redirect(url_for("auth.login"))

    if current_user.role != "admin":
        flash("Admin access required.", "danger")
        return redirect(url_for("customer.dashboard"))

    return None


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@admin.route("/dashboard")
@login_required
def dashboard():

    access_check = admin_required()

    if access_check:
        return access_check

    # Dashboard statistics
    total_customers = User.query.filter_by(
        role="customer"
    ).count()

    total_tickets = Ticket.query.count()

    open_tickets = Ticket.query.filter_by(
        status="Open"
    ).count()

    resolved_tickets = Ticket.query.filter_by(
        status="Resolved"
    ).count()

    in_progress_tickets = Ticket.query.filter_by(
        status="In Progress"
    ).count()

    # Recent tickets
    recent_tickets = Ticket.query.order_by(
        Ticket.created_at.desc()
    ).limit(10).all()

    # Ticket category analytics
    category_data = (
        db.session.query(
            Ticket.category,
            func.count(Ticket.id)
        )
        .group_by(Ticket.category)
        .all()
    )

    category_labels = [
        category or "General"
        for category, count in category_data
    ]

    category_values = [
        count
        for category, count in category_data
    ]

    # Ticket priority analytics
    priority_data = (
        db.session.query(
            Ticket.priority,
            func.count(Ticket.id)
        )
        .group_by(Ticket.priority)
        .all()
    )

    priority_labels = [
        priority or "Medium"
        for priority, count in priority_data
    ]

    priority_values = [
        count
        for priority, count in priority_data
    ]

    return render_template(
        "admin/dashboard.html",
        total_customers=total_customers,
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        resolved_tickets=resolved_tickets,
        in_progress_tickets=in_progress_tickets,
        recent_tickets=recent_tickets,
        category_labels=category_labels,
        category_values=category_values,
        priority_labels=priority_labels,
        priority_values=priority_values
    )


# --------------------------------------------------
# TICKET DETAILS
# --------------------------------------------------

@admin.route("/tickets/<int:ticket_id>")
@login_required
def ticket_details(ticket_id):

    access_check = admin_required()

    if access_check:
        return access_check

    ticket = db.session.get(Ticket, ticket_id)

    if ticket is None:
        flash("Ticket not found.", "danger")
        return redirect(url_for("admin.dashboard"))

    messages = Message.query.filter_by(
        ticket_id=ticket.id
    ).order_by(
        Message.created_at.asc()
    ).all()

    return render_template(
        "admin/ticket_details.html",
        ticket=ticket,
        messages=messages
    )


# --------------------------------------------------
# UPDATE TICKET STATUS
# --------------------------------------------------

@admin.route(
    "/tickets/<int:ticket_id>/status",
    methods=["POST"]
)
@login_required
def update_ticket_status(ticket_id):

    access_check = admin_required()

    if access_check:
        return access_check

    ticket = db.session.get(Ticket, ticket_id)

    if ticket is None:
        flash("Ticket not found.", "danger")
        return redirect(url_for("admin.dashboard"))

    allowed_statuses = [
        "Open",
        "In Progress",
        "Resolved"
    ]

    new_status = request.form.get(
        "status", ""
    ).strip()

    if new_status not in allowed_statuses:
        flash("Invalid ticket status.", "danger")
        return redirect(
            url_for(
                "admin.ticket_details",
                ticket_id=ticket.id
            )
        )

    ticket.status = new_status
    ticket.updated_at = datetime.utcnow()

    try:
        db.session.commit()
        flash(
            "Ticket status updated successfully.",
            "success"
        )
    except Exception:
        db.session.rollback()
        flash(
            "Unable to update ticket status.",
            "danger"
        )

    return redirect(
        url_for(
            "admin.ticket_details",
            ticket_id=ticket.id
        )
    )


# --------------------------------------------------
# ADMIN REPLY TO CUSTOMER
# --------------------------------------------------

@admin.route(
    "/tickets/<int:ticket_id>/reply",
    methods=["POST"]
)
@login_required
def reply_to_ticket(ticket_id):

    access_check = admin_required()

    if access_check:
        return access_check

    ticket = db.session.get(Ticket, ticket_id)

    if ticket is None:
        flash("Ticket not found.", "danger")
        return redirect(url_for("admin.dashboard"))

    if ticket.status == "Resolved":
        flash(
            "This ticket is already resolved.",
            "warning"
        )
        return redirect(
            url_for(
                "admin.ticket_details",
                ticket_id=ticket.id
            )
        )

    reply = request.form.get(
        "reply", ""
    ).strip()

    if not reply:
        flash("Reply cannot be empty.", "danger")
        return redirect(
            url_for(
                "admin.ticket_details",
                ticket_id=ticket.id
            )
        )

    if len(reply) > 5000:
        flash(
            "Reply is too long. Maximum 5000 characters.",
            "danger"
        )
        return redirect(
            url_for(
                "admin.ticket_details",
                ticket_id=ticket.id
            )
        )

    message = Message(
        content=reply,
        sender="admin",
        ticket_id=ticket.id,
        user_id=ticket.user_id
    )

    try:
        db.session.add(message)
        ticket.updated_at = datetime.utcnow()
        db.session.commit()

        flash(
            "Reply sent successfully.",
            "success"
        )

    except Exception:
        db.session.rollback()
        flash(
            "Unable to send reply.",
            "danger"
        )

    return redirect(
        url_for(
            "admin.ticket_details",
            ticket_id=ticket.id
        )
    )

@admin.route("/customers")
@login_required
def customers():

    access_check = admin_required()

    if access_check:
        return access_check

    search_query = request.args.get("search", "").strip()

    query = User.query.filter_by(role="customer")

    if search_query:
        query = query.filter(
            db.or_(
                User.name.ilike(f"%{search_query}%"),
                User.email.ilike(f"%{search_query}%")
            )
        )

    customers_list = query.order_by(
        User.created_at.desc()
    ).all()

    return render_template(
        "admin/customers.html",
        customers=customers_list,
        search_query=search_query
    )

@admin.route("/customers/<int:customer_id>")
@login_required
def customer_details(customer_id):
    access_check = admin_required()
    if access_check:
        return access_check

    customer = User.query.filter_by(
        id=customer_id,
        role="customer"
    ).first()

    if customer is None:
        flash("Customer not found.", "danger")
        return redirect(url_for("admin.customers"))

    customer_tickets = Ticket.query.filter_by(
        user_id=customer.id
    ).order_by(Ticket.created_at.desc()).all()

    return render_template(
        "admin/customer_details.html",
        customer=customer,
        customer_tickets=customer_tickets
    )

@admin.route("/tickets")
@login_required
def tickets():
    access_check = admin_required()
    if access_check:
        return access_check

    search_query = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip()
    priority_filter = request.args.get("priority", "").strip()
    category_filter = request.args.get("category", "").strip()

    query = Ticket.query

    # Search by ticket ID or subject
    if search_query:
        search_conditions = [
            Ticket.subject.ilike(f"%{search_query}%")
        ]

        if search_query.isdigit():
            search_conditions.append(
                Ticket.id == int(search_query)
            )

        query = query.filter(or_(*search_conditions))

    # Filter by status
    allowed_statuses = ["Open", "In Progress", "Resolved"]
    if status_filter in allowed_statuses:
        query = query.filter(Ticket.status == status_filter)

    # Filter by priority
    allowed_priorities = ["Low", "Medium", "High", "Critical"]
    if priority_filter in allowed_priorities:
        query = query.filter(Ticket.priority == priority_filter)

    # Filter by category
    if category_filter:
        query = query.filter(Ticket.category == category_filter)

    tickets_list = query.order_by(
        Ticket.created_at.desc()
    ).all()

    categories = [
        row[0] for row in db.session.query(Ticket.category)
        .distinct().order_by(Ticket.category).all()
        if row[0]
    ]

    return render_template(
        "admin/tickets.html",
        tickets=tickets_list,
        search_query=search_query,
        status_filter=status_filter,
        priority_filter=priority_filter,
        category_filter=category_filter,
        categories=categories
    )

@admin.route("/feedback")
@login_required
def feedback_dashboard():

    access_check = admin_required()
    if access_check:
        return access_check

    feedback_list = (
        db.session.query(Feedback, User, Ticket)
        .join(User, Feedback.user_id == User.id)
        .join(Ticket, Feedback.ticket_id == Ticket.id)
        .order_by(Feedback.created_at.desc())
        .all()
    )

    total_feedback = len(feedback_list)

    average_rating = (
        db.session.query(func.avg(Feedback.rating)).scalar() or 0
    )

    five_star = Feedback.query.filter_by(rating=5).count()
    four_star = Feedback.query.filter_by(rating=4).count()
    three_star = Feedback.query.filter_by(rating=3).count()
    two_star = Feedback.query.filter_by(rating=2).count()
    one_star = Feedback.query.filter_by(rating=1).count()

    return render_template(
        "admin/feedback.html",
        feedback_list=feedback_list,
        total_feedback=total_feedback,
        average_rating=round(float(average_rating), 2),
        five_star=five_star,
        four_star=four_star,
        three_star=three_star,
        two_star=two_star,
        one_star=one_star
    )




