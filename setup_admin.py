
from getpass import getpass

from app import app
from extensions import db
from models.user import User


def create_admin():

    print("\n===== RecallAI Admin Setup =====\n")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()

    if not name or not email:
        print("Name and email are required.")
        return

    password = getpass("Enter admin password (minimum 12 characters): ")
    confirm_password = getpass("Confirm admin password: ")

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    with app.app_context():

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            print("An account with this email already exists.")
            print("No account was changed.")
            return

        admin_user = User(
            name=name,
            email=email,
            role="admin"
        )

        admin_user.set_password(password)

        db.session.add(admin_user)
        db.session.commit()

        print("\nAdmin account created successfully!")
        print("Email:", email)
        print("Role: admin")


if __name__ == "__main__":
    create_admin()
