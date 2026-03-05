import httpx
from bs4 import BeautifulSoup
import time
import hashlib

def generate_job_id(url: str) -> str:
    """Generate a stable, unique ID for a job based on its URL."""
    return hashlib.md5(url.encode()).hexdigest()

def get_common_headers():
    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
