import os
from dotenv import load_dotenv
from src.config.definitions import ENV_PATH


load_dotenv(ENV_PATH)

# Database settings
DB_DATABASE = os.getenv("DB_DATABASE", "markdown_notes_db")
DB_USERNAME = os.getenv("DB_USERNAME", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "root")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", 5432))
API_PREFIX = os.getenv("API_PREFIX", "/api/service/v1")
DB_URL = os.getenv(
    "DB_URL",
    f"postgresql+psycopg2://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}"
)

# JWT Settings
SECRET_KEY = os.getenv("SECRET_KEY", "22a3c3212900ba493e45e5cf1fefcd4aec98df20278e17fad985a93787441c38")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
LANGUAGETOOL_URL = os.getenv("LANGUAGETOOL_URL", "https://api.languagetool.org/v2/check")