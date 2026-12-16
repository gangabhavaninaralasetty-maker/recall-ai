
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DATABASE_DIR = os.path.join(BASE_DIR, "database")
os.makedirs(DATABASE_DIR, exist_ok=True)


class Config:
    SECRET_KEY = os.getenv(
        "FLASK_SECRET_KEY",
        "dev-secret-key-change-later"
    )

    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" + os.path.join(DATABASE_DIR, "recallai.db")
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY")

    HINDSIGHT_BASE_URL = os.getenv(
        "HINDSIGHT_BASE_URL",
        "https://api.hindsight.ai"
    )

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    GROQ_MODEL = os.getenv(
        "GROQ_MODEL",
        ""
    )
