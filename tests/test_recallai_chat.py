
import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)
from app import app
from extensions import db
from models.user import User

with app.app_context():

    with app.test_client() as client:

        # Find an existing customer account.
        user = User.query.filter_by(
            role="customer"
        ).first()

        if user is None:
            print("No customer account found.")
            raise SystemExit

        # Log in through the Flask test client.
        with client.session_transaction() as session:
            session["_user_id"] = str(user.id)
            session["_fresh"] = True

        print("\nCustomer:", user.email)

        # Send a message to RecallAI.
        response = client.post(
            "/customer/api/chat",
            json={
                "message": "Can you explain how I should track my previous support ticket?.",
                "ticket_id": None
            }
        )

        print("\nHTTP Status:", response.status_code)
        print("Response:", response.get_json())

        if response.status_code == 200:
            print("\nRecallAI chat integration successful!")
        else:
            print("\nRecallAI chat integration failed.")
