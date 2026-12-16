
from datetime import datetime
from extensions import db


class Ticket(db.Model):
    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)

    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)

    category = db.Column(db.String(100), default="General")
    priority = db.Column(db.String(30), default="Medium")
    status = db.Column(db.String(30), default="Open")

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    messages = db.relationship(
        "Message",
        backref="ticket",
        lazy=True,
        cascade="all, delete-orphan"
    )

    feedback = db.relationship(
        "Feedback",
        backref="ticket",
        uselist=False,
        cascade="all, delete-orphan"
    )