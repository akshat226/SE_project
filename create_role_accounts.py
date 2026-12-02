from getpass import getpass
from app import create_app
from app.extensions import db
from app.models import User
from app.constants import ROLE_ADMINISTRATOR

app = create_app()


def create_administrator():
    username = "administrator"
    full_name = "EventSphere Administrator"

    print("\nCreating Administrator account")

    email = input("Enter Administrator email: ").strip().lower()
    password = getpass("Enter password: ")
    confirm_password = getpass("Confirm password: ")

    if not email or "@" not in email:
        print("Invalid email address.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    with app.app_context():
        existing = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()

        if existing:
            print("Account already exists.")
            return

        administrator = User(
            full_name=full_name,
            username=username,
            email=email,
            role=ROLE_ADMINISTRATOR,
            is_active=True
        )

        administrator.set_password(password)

        db.session.add(administrator)
        db.session.commit()

        print("Administrator account created successfully!")


if __name__ == "__main__":
    create_administrator()