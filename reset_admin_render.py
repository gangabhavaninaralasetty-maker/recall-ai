import os

from app import app
from extensions import db
from models.user import User

EMAIL = "gangabhavaninaralasetty2@gmail.com"

with app.app_context():

    password = os.environ.get("ADMIN_RESET_PASSWORD")

    if not password or len(password) < 12:
        raise RuntimeError(
            "ADMIN_RESET_PASSWORD missing or too short"
        )

    admin = User.query.filter_by(email=EMAIL).first()

    if admin is None:
        admin = User(
            name="Admin",
            email=EMAIL,
            role="admin"
        )

        db.session.add(admin)
        print("Admin account created.")

    elif admin.role != "admin":
        raise RuntimeError(
            "Existing account is not an admin. No changes made."
        )

    else:
        print("Existing admin account found.")

    admin.set_password(password)
    db.session.commit()

    print("Render admin password reset successfully!")
    print("LIVE ADMIN SETUP SUCCESSFUL")