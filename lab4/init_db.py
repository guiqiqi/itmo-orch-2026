import os
import time

import psycopg2


CREATE_NOTES_TABLE = """
CREATE TABLE IF NOT EXISTS notes (
    id UUID PRIMARY KEY,
    message TEXT NOT NULL CHECK (btrim(message) <> ''),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


def connect_with_retry():
    attempts = int(os.environ.get("DATABASE_CONNECT_ATTEMPTS", "30"))
    delay_seconds = float(os.environ.get("DATABASE_CONNECT_DELAY_SECONDS", "2"))

    for attempt in range(1, attempts + 1):
        try:
            return psycopg2.connect(
                host=os.environ["DATABASE_HOST"],
                port=int(os.environ["DATABASE_PORT"]),
                dbname=os.environ["POSTGRES_DB"],
                user=os.environ["POSTGRES_USER"],
                password=os.environ["POSTGRES_PASSWORD"],
                connect_timeout=5,
            )
        except psycopg2.OperationalError:
            if attempt == attempts:
                raise
            print(
                f"Database is not ready (attempt {attempt}/{attempts}); retrying in "
                f"{delay_seconds:g} seconds."
            )
            time.sleep(delay_seconds)


def main():
    connection = connect_with_retry()

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(CREATE_NOTES_TABLE)
    finally:
        connection.close()

    print("Database initialization completed.")


if __name__ == "__main__":
    main()
