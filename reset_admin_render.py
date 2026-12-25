import os
from app import app
from extensions import db
from models import User


with app.app_context():

    email = "gangabhavaninaralasetty2@gmail.com"
    password = os.environ.get("ADMIN_RESET_PASSWORD")

    if not password or len(password) < 12:
        raise RuntimeError(
            "Set ADMIN_RESET_PASSWORD with at least 12 characters"
        )

    admin = User.query.filter_by(
        email=email,
        role="admin"
    ).first()

    if admin is None:
        raise RuntimeError("Admin account not found in live database")

    admin.set_password(password)
    db.session.commit()

    print("Render admin password reset successfully!")