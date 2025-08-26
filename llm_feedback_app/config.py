"""Configuration settings for the LLM feedback app."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Latency behaviour
SECONDS_SLEEP = 0

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# App auth
USERNAME = os.getenv("USERNAME")
PASSWORD = os.getenv("PASSWORD")

# Model Configuration
MODEL_NAME = "gpt-4o-mini"
MAX_TOKENS = 500
TEMPERATURE = 0.7
MAX_HISTORY_LENGTH = 5  # max number of previous interactions to keep in context

# App Configuration
APP_TITLE = "LLM Q&A with Feedback System"
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 7861
SHARE_PUBLIC = False

# Data Storage
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
FEEDBACK_FILE = DATA_DIR / "feedback.jsonl"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)