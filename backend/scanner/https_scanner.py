"""
https_scanner.py
Checks whether the target URL uses HTTPS or redirects to HTTPS.
"""

import requests
from urllib.parse import urlparse


TIMEOUT = 10  # seconds

# Redirect status codes that indicate an intentional redirect
REDIRECT_CODES = {301, 302, 307, 308}


def check_https(url: str) -> dict:
    """
    Determine the HTTPS status of the given URL.

    Returns a dict with keys:
        status  -> "HTTPS Enabled" | "Redirects to HTTPS" | "HTTPS Not Enabled"
        pass    -> True | False
        error   -> str | None
    """
    result = {
        "status": None,
        "pass": False,
        "error": None,
    }

    parsed = urlparse(url)
    scheme = parsed.scheme.lower()

    # Already HTTPS — no further check needed
    if scheme == "https":
        result["status"] = "HTTPS Enabled"
        result["pass"] = True
        return result

    # HTTP scheme — check for redirect to HTTPS
    https_url = "https://" + url[len("http://"):]
    try:
        response = requests.get(
            url,
            timeout=TIMEOUT,
            allow_redirects=False,  # inspect the first redirect only
        )
        if (
            response.status_code in REDIRECT_CODES
            and response.headers.get("Location", "").startswith("https://")
        ):
            result["status"] = "Redirects to HTTPS"
            result["pass"] = True
        else:
            result["status"] = "HTTPS Not Enabled"
            result["pass"] = False
    except requests.exceptions.Timeout:
        result["status"] = "HTTPS Not Enabled"
        result["pass"] = False
        result["error"] = "Redirect-detection request timed out after 10 seconds"
    except requests.exceptions.ConnectionError as e:
        result["status"] = "HTTPS Not Enabled"
        result["pass"] = False
        result["error"] = f"Connection error during redirect detection: {e}"
    except requests.exceptions.RequestException as e:
        result["status"] = "HTTPS Not Enabled"
        result["pass"] = False
        result["error"] = f"Request failed: {e}"

    return result
