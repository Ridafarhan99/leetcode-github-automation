import os
from dotenv import load_dotenv

load_dotenv()

LEETCODE_USERNAME = os.getenv("LEETCODE_USERNAME")
BASE_URL = os.getenv("BASE_URL")
LEETCODE_SESSION = os.getenv("LEETCODE_SESSION")

if not LEETCODE_USERNAME:
    raise ValueError("LEETCODE_USERNAME is missing from .env")

if not BASE_URL:
    raise ValueError("BASE_URL is missing from .env")

if not LEETCODE_SESSION:
    raise ValueError("LEETCODE_SESSION is missing from .env")

LEETCODE_CSRF_TOKEN = os.getenv("LEETCODE_CSRF_TOKEN")

if not LEETCODE_CSRF_TOKEN:
    raise ValueError("LEETCODE_CSRF_TOKEN is missing from .env")
