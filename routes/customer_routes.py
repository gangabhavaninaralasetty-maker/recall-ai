
from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    current_app,
    redirect,
    url_for,
    flash
)
from services.memory_summary_service import generate_memory_summary
from flask_login import login_required, current_user
from sqlalchemy import func

from extensions import db, limiter

from models.ticket import Ticket
from models.message import Message
from models.feedback import Feedback

from services.groq_service import generate_reply

from services.hindsight_service import (
    create_customer_bank,
    recall_customer_memory,
    retain_customer_memory,
    reflect_customer_memory
)


# ============================================================
# BLUEPRINT
# ============================================================

customer = Blueprint(
    "customer",
    __name__,
    url_prefix="/customer"
)


# ============================================================
# CUSTOMER ACCESS CHECK
# ============================================================

def is_customer():
    return current_user.is_authenticated and current_user.role == "customer"


# ============================================================
# CUSTOMER DASHBOARD
# ============================================================

@customer.route("/dashboard")
@login_required
def dashboard():

    if not is_customer():
        return "Access denied. Customer account required.", 403

    total_tickets = Ticket.query.filter_by(
        user_id=current_user.id
    ).count()

    total_conversations = (
        db.session.query(
            func.count(func.distinct(Message.ticket_id))
        )
        .filter(Message.user_id == current_user.id)
        .scalar() or 0
    )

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


# ============================================================
# CUSTOMER CHAT PAGE
# ============================================================

@customer.route("/chat")
@login_required
def chat():

    if not is_customer():
        return "Access denied.", 403

    return render_template(
        "customer/chat.html",
        user=current_user,
        ticket_id=request.args.get("ticket_id", type=int)
    )


# ============================================================
# AI CHAT API - GROQ + HINDSIGHT
# ============================================================

@customer.route("/api/chat", methods=["POST"])
@login_required
@limiter.limit("10 per minute")
def chat_api():

    if not is_customer():
        return jsonify({"error": "Customer access required."}), 403

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "")
    ticket_id = data.get("ticket_id")

    if not isinstance(user_message, str):
        return jsonify({"error": "Invalid message format."}), 400

    user_message = user_message.strip()

    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400

    if len(user_message) > 2000:
        return jsonify({"error": "Message is too long."}), 400

    # --------------------------------------------------------
    # CREATE OR RETRIEVE CUSTOMER TICKET
    # --------------------------------------------------------

    if ticket_id is None:

        ticket = Ticket(
            subject=user_message[:80],
            description=user_message,
            category="General",
            priority="Medium",
            status="Open",
            user_id=current_user.id
        )

        db.session.add(ticket)
        db.session.flush()

    else:

        try:
            ticket_id = int(ticket_id)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid conversation ID."}), 400

        ticket = Ticket.query.filter_by(
            id=ticket_id,
            user_id=current_user.id
        ).first()

        if not ticket:
            return jsonify({"error": "Conversation not found."}), 404

    # --------------------------------------------------------
    # SAVE CUSTOMER MESSAGE
    # --------------------------------------------------------

    try:

        customer_message = Message(
            content=user_message,
            sender="user",
            ticket_id=ticket.id,
            user_id=current_user.id
        )

        db.session.add(customer_message)
        db.session.commit()

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Customer message saving failed."
        )

        return jsonify({
            "error": "Could not save your message."
        }), 500

    # --------------------------------------------------------
    # HINDSIGHT: CREATE CUSTOMER MEMORY BANK
    # --------------------------------------------------------

    memory_context = ""
    memory_used = False

    try:

        create_customer_bank(current_user.id)

        current_app.logger.info(
            "Hindsight bank ready for customer %s",
            current_user.id
        )

    except Exception:

        current_app.logger.exception(
            "Hindsight bank creation failed."
        )

    # --------------------------------------------------------
    # HINDSIGHT: RECALL PREVIOUS CUSTOMER MEMORY
    # --------------------------------------------------------

    try:

        # Search for preferences and previous support history
        # relevant to the customer's current question.

        recall_query = (
            "Retrieve relevant previous customer support memories, "
            "including customer preferences, preferred language, "
            "previous issues and confirmed resolutions. "
            "Pay special attention to information relevant to: "
            + user_message
        )

        memory_context = recall_customer_memory(
            current_user.id,
            recall_query
        )

        memory_used = bool(memory_context and memory_context.strip())

        current_app.logger.info(
            "Hindsight recall completed. Customer ID: %s, Memory found: %s",
            current_user.id,
            memory_used
        )

        if memory_used:
            current_app.logger.info(
                "Retrieved memory length: %s characters",
                len(memory_context)
            )

        else:
            current_app.logger.info(
                "No relevant previous memory found for customer %s",
                current_user.id
            )

    except Exception:

        current_app.logger.exception(
            "Hindsight recall failed for customer %s",
            current_user.id
        )

    # --------------------------------------------------------
    # GROQ: GENERATE RESPONSE USING RECALLED MEMORY
    # --------------------------------------------------------

    try:

        ai_reply = generate_reply(
            user_message,
            memory_context=memory_context
        )

        if not ai_reply:
            raise RuntimeError("AI returned an empty response.")

        assistant_message = Message(
            content=ai_reply,
            sender="assistant",
            ticket_id=ticket.id,
            user_id=current_user.id
        )

        db.session.add(assistant_message)
        db.session.commit()

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Groq response generation failed."
        )

        return jsonify({
            "error": "AI service is temporarily unavailable.",
            "ticket_id": ticket.id
        }), 502

    # --------------------------------------------------------
    # HINDSIGHT: RETAIN CUSTOMER MEMORY
    # --------------------------------------------------------

    sensitive_terms = (
        "password",
        "passcode",
        "otp",
        "one-time password",
        "credit card",
        "debit card",
        "cvv",
        "bank account",
        "aadhaar",
        "api key",
        "secret key"
    )

    lower_message = user_message.lower()

    contains_sensitive_topic = any(
        term in lower_message
        for term in sensitive_terms
    )

    if not contains_sensitive_topic:

        conversation_text = (
            f"Customer message: {user_message}\n"
            f"Assistant response: {ai_reply}"
        )

        try:
            memory_note = generate_memory_summary(conversation_text)

            if not memory_note:
                memory_note = conversation_text

            retain_customer_memory(
                user_id=current_user.id,
                content=memory_note,
                ticket_id=ticket.id
            )

            current_app.logger.info(
                "Hindsight retention completed for customer %s",
                current_user.id
            )

        except Exception:

            current_app.logger.exception(
                "Hindsight retention failed for customer %s",
                current_user.id
            )

    else:

        current_app.logger.warning(
            "Memory retention skipped for sensitive-topic message. Customer: %s",
            current_user.id
        )

    # --------------------------------------------------------
    # API RESPONSE
    # --------------------------------------------------------

    return jsonify({
        "reply": ai_reply,
        "ticket_id": ticket.id,
        "memory_used": memory_used
    }), 200


# ============================================================
# GET MESSAGES FROM A CONVERSATION
# ============================================================

@customer.route(
    "/api/conversations/<int:ticket_id>/messages",
    methods=["GET"]
)
@login_required
def get_conversation_messages(ticket_id):

    if not is_customer():
        return jsonify({"error": "Customer access required."}), 403

    ticket = Ticket.query.filter_by(
        id=ticket_id,
        user_id=current_user.id
    ).first()

    if not ticket:
        return jsonify({"error": "Conversation not found."}), 404

    messages = Message.query.filter_by(
        ticket_id=ticket.id,
        user_id=current_user.id
    ).order_by(
        Message.created_at.asc()
    ).all()

    return jsonify({
        "ticket_id": ticket.id,
        "subject": ticket.subject,
        "status": ticket.status,
        "messages": [
            {
                "id": message.id,
                "content": message.content,
                "sender": message.sender,
                "created_at": message.created_at.isoformat()
            }
            for message in messages
        ]
    }), 200


# ============================================================
# GET ALL CUSTOMER CONVERSATIONS
# ============================================================

@customer.route("/api/conversations", methods=["GET"])
@login_required
def get_customer_conversations():

    if not is_customer():
        return jsonify({"error": "Customer access required."}), 403

    tickets = Ticket.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Ticket.updated_at.desc()
    ).all()

    conversations = []

    for ticket in tickets:

        last_message = Message.query.filter_by(
            ticket_id=ticket.id,
            user_id=current_user.id
        ).order_by(
            Message.created_at.desc()
        ).first()

        conversations.append({
            "ticket_id": ticket.id,
            "subject": ticket.subject,
            "category": ticket.category,
            "status": ticket.status,
            "priority": ticket.priority,
            "created_at": ticket.created_at.isoformat(),
            "updated_at": ticket.updated_at.isoformat(),
            "last_message": (
                last_message.content[:120]
                if last_message else ""
            )
        })

    return jsonify({
        "total": len(conversations),
        "conversations": conversations
    }), 200


# ============================================================
# CUSTOMER MY TICKETS
# ============================================================

@customer.route("/tickets")
@login_required
def my_tickets():

    if not is_customer():
        return "Customer access required.", 403

    tickets = Ticket.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Ticket.updated_at.desc()
    ).all()

    return render_template(
        "customer/my_tickets.html",
        tickets=tickets
    )


# ============================================================
# CUSTOMER FEEDBACK
# ============================================================

@customer.route(
    "/tickets/<int:ticket_id>/feedback",
    methods=["GET", "POST"]
)
@login_required
def submit_feedback(ticket_id):

    if not is_customer():
        return "Customer access required.", 403

    ticket = Ticket.query.filter_by(
        id=ticket_id,
        user_id=current_user.id
    ).first()

    if ticket is None:
        flash("Ticket not found.", "danger")
        return redirect(url_for("customer.my_tickets"))

    if ticket.status != "Resolved":
        flash(
            "Feedback is available only for resolved tickets.",
            "warning"
        )
        return redirect(url_for("customer.my_tickets"))

    existing_feedback = Feedback.query.filter_by(
        ticket_id=ticket.id,
        user_id=current_user.id
    ).first()

    if existing_feedback:
        flash(
            "You have already submitted feedback for this ticket.",
            "info"
        )
        return redirect(url_for("customer.my_tickets"))

    if request.method == "POST":

        try:
            rating = int(request.form.get("rating", "0"))
        except (ValueError, TypeError):
            rating = 0

        comment = request.form.get("comment", "").strip()

        if rating not in range(1, 6):
            flash("Please select a rating between 1 and 5.", "danger")
            return render_template(
                "customer/feedback.html",
                ticket=ticket
            )

        if len(comment) > 1000:
            flash("Feedback must be 1000 characters or fewer.", "danger")
            return render_template(
                "customer/feedback.html",
                ticket=ticket
            )

        feedback = Feedback(
            rating=rating,
            comment=comment,
            user_id=current_user.id,
            ticket_id=ticket.id
        )

        try:

            db.session.add(feedback)
            db.session.commit()

            flash(
                "Thank you! Your feedback was submitted.",
                "success"
            )

            return redirect(url_for("customer.my_tickets"))

        except Exception:

            db.session.rollback()

            current_app.logger.exception(
                "Feedback submission failed."
            )

            flash(
                "Unable to submit feedback. Please try again.",
                "danger"
            )

    return render_template(
        "customer/feedback.html",
        ticket=ticket
    )


# ============================================================
# CUSTOMER MY MEMORY
# ============================================================

@customer.route("/memory")
@login_required
def my_memory():

    if not is_customer():
        return "Customer access required.", 403

    memory_summary = ""
    memory_available = True

    try:

        create_customer_bank(current_user.id)

        memory_summary = reflect_customer_memory(
            current_user.id,
            (
                "Summarize useful customer support history, "
                "recurring support issues, customer preferences, "
                "preferred communication language and confirmed "
                "resolutions. Do not include passwords, API keys, "
                "financial secrets or unnecessary sensitive information."
            )
        )

    except Exception:

        current_app.logger.exception(
            "Could not retrieve memory for customer %s",
            current_user.id
        )

        memory_available = False

    return render_template(
        "customer/my_memory.html",
        memory_summary=memory_summary,
        memory_available=memory_available
    )