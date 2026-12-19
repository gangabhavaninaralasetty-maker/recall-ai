
import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

from app import app
from extensions import db
from models.user import User
from services.hindsight_service import create_customer_bank


with app.app_context():
    user = User.query.first()

    if user is None:
        print("No customer account found.")
    else:
        try:
            bank_id = create_customer_bank(user.id)
            print("Hindsight connection successful!")
            print("Customer memory bank created:", bank_id)

        except Exception as error:
            print("Hindsight connection failed.")
            print("Error:", error)
