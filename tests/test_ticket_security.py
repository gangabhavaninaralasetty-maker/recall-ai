import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
sys.path.insert(0, PROJECT_ROOT)

from app import app
from extensions import db
from models.user import User
from models.ticket import Ticket


with app.app_context():

    with app.test_client() as client:

        # Create two test customers
        user_a = User.query.filter_by(
            email="customer_a_test@example.com"
        ).first()

        if not user_a:
            user_a = User(
                name="Customer A",
                email="customer_a_test@example.com",
                role="customer"
            )
            user_a.set_password("TestPassword123")
            db.session.add(user_a)

        user_b = User.query.filter_by(
            email="customer_b_test@example.com"
        ).first()

        if not user_b:
            user_b = User(
                name="Customer B",
                email="customer_b_test@example.com",
                role="customer"
            )
            user_b.set_password("TestPassword123")
            db.session.add(user_b)

        db.session.commit()

        # Create a ticket belonging to Customer B
        ticket = Ticket(
            subject="Private test ticket",
            description="Customer B private support issue",
            user_id=user_b.id
        )

        db.session.add(ticket)
        db.session.commit()

        ticket_id = ticket.id

        # Log in as Customer A
        with client.session_transaction() as session:
            session["_user_id"] = str(user_a.id)
            session["_fresh"] = True

        # Customer A attempts to access Customer B's ticket
        response = client.post(
            "/customer/api/chat",
            json={
                "message": "Accessing another customer's ticket",
                "ticket_id": ticket_id
            }
        )

        print("HTTP Status:", response.status_code)
        print("Response:", response.get_json())

        if response.status_code == 404:
            print("\nPASS: Customer A cannot access Customer B's ticket.")
        else:
            print("\nCHECK: Ticket ownership security needs investigation.")