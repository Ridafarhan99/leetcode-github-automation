import os
from dotenv import load_dotenv

load_dotenv()

LEETCODE_USERNAME = os.getenv("LEETCODE_USERNAME")
BASE_URL = os.getenv("BASE_URL")

if not LEETCODE_USERNAME:
    raise ValueError("LEETCODE_USERNAME is missing from .env")

if not BASE_URL:
    raise ValueError("BASE_URL is missing from .env")
