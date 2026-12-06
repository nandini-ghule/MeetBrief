
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    JSON_SORT_KEYS = False
