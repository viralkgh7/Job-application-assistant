import os

from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("MODEL", "google_genai:gemini-3.5-flash-lite")
PASS_SCORE = 8        # critic score (out of 10) needed to skip further revisions
MAX_REVISIONS = 3     # hard cap so the writer/critic loop always ends
DB_PATH = "checkpoints.db"
OUTPUT_DIR = "outputs"
