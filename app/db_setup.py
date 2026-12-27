import argparse
import os
from pathlib import Path

import psycopg


def read_password(variable: str) -> str:
    password = Path(os.environ[variable]).read_text(encoding="utf-8").rstrip("\r\n")
    if not password:
        raise ValueError(f"{variable} points to an empty password file")
    return password


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("bootstrap", "grant"))
    action = parser.parse_args().action

    with psycopg.connect(
        host=os.environ["DATABASE_HOST"],
        dbname=os.environ["DATABASE_NAME"],
        user=os.environ["DATABASE_USER"],
        password=read_password("DATABASE_PASSWORD_FILE"),
    ) as connection:
        with connection.cursor() as cursor:
            if action == "bootstrap":
                cursor.execute(
                    """
                    SELECT to_regclass('public.notes'),
                           to_regclass('public.alembic_version'),
                           EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'app'),
                           EXISTS (
                               SELECT 1 FROM pg_roles
                               WHERE rolname IN ('pilote_migration', 'pilote_api')
                           )
                    """
                )
                existing = cursor.fetchone()
                if existing is None or any(existing):
                    raise RuntimeError(
                        "Existing application data or roles detected; "
                        "bootstrap requires a new database."
                    )

                cursor.execute(
                    "SELECT set_config('kassatech.migration_password', %s, true)",
                    (read_password("MIGRATION_PASSWORD_FILE"),),
                )
                cursor.execute(
                    "SELECT set_config('kassatech.api_password', %s, true)",
                    (read_password("API_PASSWORD_FILE"),),
                )
                cursor.execute(
                    """
                    DO $$
                    BEGIN
                        EXECUTE format('CREATE ROLE pilote_migration LOGIN PASSWORD %L',
                                       current_setting('kassatech.migration_password'));
                        EXECUTE format('CREATE ROLE pilote_api LOGIN PASSWORD %L',
                                       current_setting('kassatech.api_password'));
                    END
                    $$
                    """
                )
                cursor.execute("REVOKE ALL ON DATABASE pilote FROM PUBLIC")
                cursor.execute(
                    "GRANT CONNECT ON DATABASE pilote TO pilote_migration, pilote_api"
                )
                cursor.execute("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
                cursor.execute("CREATE SCHEMA app AUTHORIZATION pilote_migration")
                cursor.execute("GRANT USAGE ON SCHEMA app TO pilote_api")
                cursor.execute(
                    "ALTER ROLE pilote_migration IN DATABASE pilote SET search_path = app"
                )
                cursor.execute(
                    "ALTER ROLE pilote_api IN DATABASE pilote SET search_path = app"
                )
                print("Database roles and schema created.")
            else:
                cursor.execute(
                    "GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE app.notes TO pilote_api"
                )
                cursor.execute(
                    "GRANT USAGE ON ALL SEQUENCES IN SCHEMA app TO pilote_api"
                )
                print("API permissions granted.")


if __name__ == "__main__":
    main()
