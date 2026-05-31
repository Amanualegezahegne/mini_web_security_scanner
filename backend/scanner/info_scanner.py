"""
info_scanner.py
Gathers basic website information: DNS resolution, HTTP status, and Server header.
"""

import socket
import requests


TIMEOUT = 10  # seconds


def gather_info(url: str) -> dict:
    """
    Resolve the domain, fetch the URL, and extract basic info.

    Returns a dict with keys:
        domain, ip_addresses, status_code, server, error
    """
    result = {
        "domain": None,
        "ip_addresses": [],
        "status_code": None,
        "server": "Not disclosed",
        "error": None,
    }

    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        domain = parsed.hostname
        result["domain"] = domain

        # DNS resolution
        addr_infos = socket.getaddrinfo(domain, None)
        ips = list({info[4][0] for info in addr_infos})
        result["ip_addresses"] = ips

    except socket.gaierror as e:
        result["error"] = f"DNS resolution failed: {e}"
        return result

    # HTTP GET request
    try:
        response = requests.get(url, timeout=TIMEOUT, allow_redirects=True)
        result["status_code"] = response.status_code
        result["server"] = response.headers.get("Server", "Not disclosed")
    except requests.exceptions.Timeout:
        result["error"] = "HTTP request timed out after 10 seconds"
    except requests.exceptions.ConnectionError as e:
        result["error"] = f"Connection error: {e}"
    except requests.exceptions.RequestException as e:
        result["error"] = f"Request failed: {e}"

    return result
