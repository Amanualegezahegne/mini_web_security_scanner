"""
header_scanner.py
Checks for the presence and values of important HTTP security headers.
"""

import requests


TIMEOUT = 10  # seconds

# The four required security headers and their descriptions
SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "Prevents cross-site scripting (XSS) attacks by restricting the sources "
        "from which scripts and other resources can be loaded. "
        "Without it, attackers can inject malicious scripts into your pages."
    ),
    "X-Frame-Options": (
        "Prevents clickjacking attacks by controlling whether the page can be "
        "embedded in an <iframe>. "
        "Without it, attackers can overlay invisible frames to trick users into clicking."
    ),
    "Strict-Transport-Security": (
        "Forces browsers to use HTTPS for all future requests to the domain, "
        "preventing protocol-downgrade attacks. "
        "Without it, users may be silently redirected to an insecure HTTP connection."
    ),
    "X-Content-Type-Options": (
        "Prevents MIME-type sniffing by instructing browsers to respect the declared "
        "Content-Type header. "
        "Without it, browsers may misinterpret files and execute malicious content."
    ),
}


def check_headers(url: str) -> dict:
    """
    Fetch the URL and inspect its security headers.

    Returns a dict with key 'headers', a list of per-header dicts:
        name        -> header name
        status      -> "present" | "missing" | "unavailable"
        value       -> header value string or None
        description -> two-sentence security description
    Also includes a top-level 'error' key if the request failed.
    """
    result = {
        "headers": [],
        "error": None,
    }

    response_headers = None
    try:
        response = requests.get(url, timeout=TIMEOUT, allow_redirects=True)
        response_headers = response.headers
    except requests.exceptions.Timeout:
        result["error"] = "Request timed out after 10 seconds"
    except requests.exceptions.ConnectionError as e:
        result["error"] = f"Connection error: {e}"
    except requests.exceptions.RequestException as e:
        result["error"] = f"Request failed: {e}"

    for header_name, description in SECURITY_HEADERS.items():
        if response_headers is None:
            # Could not retrieve response
            entry = {
                "name": header_name,
                "status": "unavailable",
                "value": None,
                "description": description,
            }
        elif header_name in response_headers:
            entry = {
                "name": header_name,
                "status": "present",
                "value": response_headers[header_name],
                "description": description,
            }
        else:
            entry = {
                "name": header_name,
                "status": "missing",
                "value": None,
                "description": description,
            }
        result["headers"].append(entry)

    return result
