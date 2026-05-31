"""
validator.py
Server-side URL validation shared by the API layer.
"""

from urllib.parse import urlparse


MAX_URL_LENGTH = 2048
ALLOWED_SCHEMES = {"http", "https"}


def validate_url(url: str) -> tuple[bool, str | None]:
    """
    Validate a URL string.

    Returns (True, None) when valid.
    Returns (False, error_message) when invalid.
    """
    if not url or not url.strip():
        return False, "URL is required"

    if len(url) > MAX_URL_LENGTH:
        return False, f"URL must not exceed {MAX_URL_LENGTH} characters"

    try:
        parsed = urlparse(url)
    except Exception:
        return False, "Please enter a valid URL starting with http:// or https://"

    if parsed.scheme not in ALLOWED_SCHEMES:
        return False, "Please enter a valid URL starting with http:// or https://"

    if not parsed.hostname:
        return False, "Please enter a valid URL starting with http:// or https://"

    return True, None
