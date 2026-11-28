import os
import sys
from pathlib import Path

# Ensure backend/ is on sys.path so `database`, `routes`, `services`, `schemas` resolve
BACKEND_DIR = str(Path(__file__).resolve().parent.parent / "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from database import init_db
from main import app

# Ensure DB tables and seed data exist on serverless cold start
init_db()
