"""
ssl_scanner.py
Retrieves and inspects the SSL/TLS certificate of an HTTPS target.
"""

import ssl
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse


def check_ssl(url: str) -> dict:
    """
    Connect to the target host over TLS and inspect its certificate.

    Returns a dict with keys:
        applicable      -> bool (False when scheme is http)
        status          -> "Valid" | "Expiring Soon" | "Expired" | "Error" | "Not Applicable"
        subject         -> common name string or None
        issuer          -> issuer string or None
        valid_from      -> ISO date string or None
        expires_on      -> ISO date string or None
        days_remaining  -> int or None
        hostname_mismatch -> bool
        error           -> str or None
    """
    result = {
        "applicable": True,
        "status": None,
        "subject": None,
        "issuer": None,
        "valid_from": None,
        "expires_on": None,
        "days_remaining": None,
        "hostname_mismatch": False,
        "error": None,
    }

    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    hostname = parsed.hostname
    port = parsed.port or 443

    # Not applicable for plain HTTP
    if scheme != "https":
        result["applicable"] = False
        result["status"] = "Not Applicable"
        return result

    context = ssl.create_default_context()

    try:
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
    except ssl.SSLCertVerificationError as e:
        result["status"] = "Error"
        result["error"] = f"Certificate verification failed: {e}"
        return result
    except ssl.SSLError as e:
        result["status"] = "Error"
        result["error"] = f"SSL handshake error: {e}"
        return result
    except (socket.timeout, TimeoutError):
        result["status"] = "Error"
        result["error"] = "Connection timed out after 10 seconds"
        return result
    except ConnectionRefusedError:
        result["status"] = "Error"
        result["error"] = f"Connection refused on port {port}"
        return result
    except OSError as e:
        result["status"] = "Error"
        result["error"] = f"Connection error: {e}"
        return result

    # --- Parse certificate fields ---

    # Subject common name
    subject_dict = dict(x[0] for x in cert.get("subject", []))
    result["subject"] = subject_dict.get("commonName")

    # Issuer
    issuer_dict = dict(x[0] for x in cert.get("issuer", []))
    result["issuer"] = issuer_dict.get("organizationName") or issuer_dict.get("commonName")

    # Validity dates  (format: 'May  5 12:00:00 2025 GMT')
    not_before_str = cert.get("notBefore")
    not_after_str = cert.get("notAfter")

    if not_before_str:
        not_before = datetime.strptime(not_before_str, "%b %d %H:%M:%S %Y %Z").replace(
            tzinfo=timezone.utc
        )
        result["valid_from"] = not_before.date().isoformat()

    if not_after_str:
        not_after = datetime.strptime(not_after_str, "%b %d %H:%M:%S %Y %Z").replace(
            tzinfo=timezone.utc
        )
        result["expires_on"] = not_after.date().isoformat()

        now = datetime.now(tz=timezone.utc)
        delta = not_after - now
        days_remaining = int(delta.total_seconds() // 86400)  # truncate, not round
        result["days_remaining"] = days_remaining

        if days_remaining < 0:
            result["status"] = "Expired"
        elif days_remaining <= 30:
            result["status"] = "Expiring Soon"
        else:
            result["status"] = "Valid"

    # --- Hostname mismatch check ---
    san_list = []
    for san_type, san_value in cert.get("subjectAltName", []):
        if san_type == "DNS":
            san_list.append(san_value.lower())

    cn = (result["subject"] or "").lower()
    host = (hostname or "").lower()

    def _matches(pattern: str, host: str) -> bool:
        """Simple wildcard match for *.example.com patterns."""
        if pattern.startswith("*."):
            suffix = pattern[2:]
            parts = host.split(".", 1)
            return len(parts) == 2 and parts[1] == suffix
        return pattern == host

    if san_list:
        matched = any(_matches(s, host) for s in san_list)
    else:
        matched = _matches(cn, host)

    result["hostname_mismatch"] = not matched

    return result
