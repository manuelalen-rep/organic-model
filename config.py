import os

DB_CONFIG = {
    "database": os.getenv("MYSQL_DATABASE", "raw"),  # Cambiado 'dbname' por 'database'
    "user": os.getenv("MYSQL_USER", "test_org"),
    "password": os.getenv("MYSQL_PASSWORD", "test"),
    "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("MYSQL_PORT", 3306))
}

REPO_PATH = os.getenv("REPO_PATH", "./")