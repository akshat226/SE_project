from app import create_app
from app.extensions import db
from app.models import User, Event, Registration, AdminRequest
from sqlalchemy import text

app = create_app()


def migrate_database():
    with app.app_context():

        print("Starting safe database migration...")

        # Create missing tables without deleting existing tables.
        db.create_all()

        print("Checking registration table columns...")

        statements = [
            """
            ALTER TABLE registrations
            ADD COLUMN IF NOT EXISTS participant_full_name VARCHAR(100)
            """,
            """
            ALTER TABLE registrations
            ADD COLUMN IF NOT EXISTS participant_email VARCHAR(120)
            """,
            """
            ALTER TABLE registrations
            ADD COLUMN IF NOT EXISTS participant_mobile VARCHAR(20)
            """,
            """
            ALTER TABLE registrations
            ADD COLUMN IF NOT EXISTS participant_department VARCHAR(100)
            """,
            """
            ALTER TABLE registrations
            ADD COLUMN IF NOT EXISTS participant_year_class VARCHAR(50)
            """,
            """
            ALTER TABLE registrations
            ADD COLUMN IF NOT EXISTS additional_requirements TEXT
            """,
        ]

        # Execute all changes safely.
        with db.engine.begin() as connection:
            for statement in statements:
                connection.execute(text(statement))

        print("Registration columns updated successfully!")
        print("Admin requests table created or already exists.")
        print("Safe database migration completed successfully!")


if __name__ == "__main__":
    migrate_database()
