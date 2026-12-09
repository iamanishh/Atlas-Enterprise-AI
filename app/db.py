import json
from contextlib import contextmanager
import psycopg
from psycopg.rows import dict_row
from app.config import settings


@contextmanager
def connection():
    url = settings().database_url
    if not url:
        raise RuntimeError('Database URL is missing from .env')
    with psycopg.connect(url, row_factory=dict_row, connect_timeout=10) as conn:
        yield conn


def audit(conn, actor, tenant, action, detail):
    conn.execute('INSERT INTO audit_events (actor,tenant_id,action,detail) VALUES (%s,%s,%s,%s)',
                 (actor, tenant, action, json.dumps(detail)))


# Gets the database URL from the application's .env settings.
# Checks whether the URL is available; raises an error if it is missing.
# Opens a PostgreSQL connection and automatically closes it when finished.
# The audit() function records who performed an action, for which tenant, and what happened.
# json.dumps() converts the extra event details into JSON format before saving them in the database.