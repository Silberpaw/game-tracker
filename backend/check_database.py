from sqlalchemy import text

from app.database.session import engine


def check_database():
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        )

        database, user = result.one()

        print("Database connection successful!")
        print(f"Database: {database}")
        print(f"User: {user}")


if __name__ == "__main__":
    check_database()