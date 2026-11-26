from psycopg import Connection, connect

from app.core.config import settings


def get_connection() -> Connection:
    return connect(settings.database_url)


def database_status() -> dict:
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT version()")
                postgres_version = cursor.fetchone()[0].split(",")[0]
                cursor.execute(
                    "SELECT extversion FROM pg_extension WHERE extname = 'postgis'"
                )
                postgis_row = cursor.fetchone()
    except Exception as exc:
        return {
            "connected": False,
            "postgres": None,
            "postgis": None,
            "error": str(exc),
        }

    return {
        "connected": True,
        "postgres": postgres_version,
        "postgis": postgis_row[0] if postgis_row else None,
    }
