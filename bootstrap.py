import os
from pathlib import Path
from dotenv import load_dotenv

def load_env():
    env_path = Path(__file__).parent / ".env"
    load_dotenv(env_path)