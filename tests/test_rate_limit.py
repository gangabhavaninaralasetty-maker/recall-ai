
import os
import sys
import re

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
sys.path.insert(0, PROJECT_ROOT)

from app import app
from extensions import db
from models.user import User
import routes.customer_routes as customer_routes


# Replace external AI and Hindsight calls with test functions.
customer_routes.create_customer_bank = lambda user_id: None
customer_routes.recall_customer_memory = lambda user_id, query: ""
customer_routes.retain_customer_memory = lambda **kwargs: None
customer_routes.generate_reply = lambda message, memory_context="": (
    "This is a test response from RecallAI."
)

app.config["TESTING"] = True

with app.app_context():

    with app.test_client() as client:

        user = User.query.filter_by(
            role="customer"
        ).first()

        if user is None:
            print("No customer account found.")
            raise SystemExit

        # Log in the test customer.
        with client.session_transaction() as session:
            session["_user_id"] = str(user.id)
            session["_fresh"] = True

        # Load the chat page to obtain its CSRF token.
        page = client.get("/customer/chat")

        if page.status_code != 200:
            print("Could not load chat page:", page.status_code)
            raise SystemExit

        html = page.get_data(as_text=True)

        match = re.search(
            r'<meta name="csrf-token" content="([^"]+)"',
            html
        )

        if not match:
            print("CSRF meta tag not found in chat.html.")
            raise SystemExit

        csrf_token = match.group(1)

        print("\nSending 11 test requests...\n")

        results = []

        for number in range(1, 12):

            response = client.post(
                "/customer/api/chat",
                json={
                    "message": f"Rate limit test message {number}",
                    "ticket_id": None
                },
                headers={
                    "X-CSRFToken": csrf_token
                }
            )

            results.append(response.status_code)

            print(
                f"Request {number}: HTTP {response.status_code}"
            )

        if results[:10] == [200] * 10 and results[10] == 429:
            print("\nPASS: Rate limiting works correctly.")
        else:
            print("\nCHECK: Unexpected rate limit results.")
            print("Statuses:", results)
