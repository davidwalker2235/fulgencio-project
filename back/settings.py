"""Environment settings for photo registration and robot coordination."""

import os
from dotenv import load_dotenv

load_dotenv()

FIREBASE_DATABASE_URL = os.getenv("FIREBASE_DATABASE_URL", "")
FIREBASE_SERVICE_ACCOUNT_JSON = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "")
FIREBASE_SERVICE_ACCOUNT_FILE = os.getenv("FIREBASE_SERVICE_ACCOUNT_FILE", "")
ROBOT_API_KEY = os.getenv("ROBOT_API_KEY", "").strip()
DATABASE_URL = os.getenv("DATABASE_URL", "")
POSTGRES_CONNECT_TIMEOUT_SECONDS = int(
    os.getenv("POSTGRES_CONNECT_TIMEOUT_SECONDS", "60")
)
POSTGRES_CONNECT_RETRY_ATTEMPTS = int(os.getenv("POSTGRES_CONNECT_RETRY_ATTEMPTS", "5"))
POSTGRES_CONNECT_RETRY_BASE_SECONDS = float(
    os.getenv("POSTGRES_CONNECT_RETRY_BASE_SECONDS", "1.0")
)
POSTGRES_CONNECT_MAX_TOTAL_SECONDS = float(
    os.getenv("POSTGRES_CONNECT_MAX_TOTAL_SECONDS", "45")
)
LITELLM_IMAGE_API_BASE = os.getenv("LITELLM_IMAGE_API_BASE", "").strip().rstrip("/")
LITELLM_IMAGE_API_KEY = os.getenv("LITELLM_IMAGE_API_KEY", "").strip()
LITELLM_IMAGE_MODEL = os.getenv("LITELLM_IMAGE_MODEL", "gpt-image-2").strip()
IMAGE_GENERATION_PROMPT = os.getenv(
    "IMAGE_GENERATION_PROMPT",
    "Make an exaggerated caricature of the person appearing in this photo in a line drawing style. I want the details to be as minimalist as possible while preserving the exaggerated proportions. I want the teeth to appear as a single piece, meaning that the separation between the teeth should not be visible. Avoid grey colors, all lines must be black. The background should be white and empty, with no additional elements or distractions. The final image should be a clean and simple line drawing that captures the essence of the caricature in a minimalist way. This picture will be drawn by a robot arm so the lines should be connected together avoiding unnecessary gaps.",
)

CORS_ORIGINS = [
    value.strip()
    for value in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:8080,http://127.0.0.1:3000,http://127.0.0.1:8080",
    ).split(",")
    if value.strip() and "*" not in value
]
CORS_ORIGIN_REGEX = os.getenv("CORS_ORIGIN_REGEX", "")
