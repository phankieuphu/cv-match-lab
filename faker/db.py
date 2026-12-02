import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

# Load faker/.env (next to this file) regardless of the current working directory.
load_dotenv(Path(__file__).with_name(".env"))


def get_connection():
    """Open a PostgreSQL connection using the settings in .env."""
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
