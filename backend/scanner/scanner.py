"""
scanner.py
Orchestrates all individual scan checks and assembles the Security_Report.
"""

from .info_scanner import gather_info
from .https_scanner import check_https
from .header_scanner import check_headers
from .ssl_scanner import check_ssl
from .score_engine import compute_score
from .validator import validate_url


def run_scan(url: str) -> dict:
    """
    Run all security checks against the given URL and return a Security_Report.

    The report structure:
    {
        "url": str,
        "info": { domain, ip_addresses, status_code, server, error },
        "https": { status, pass, error },
        "headers": { headers: [...], error },
        "ssl": { applicable, status, subject, issuer, valid_from, expires_on,
                 days_remaining, hostname_mismatch, error },
        "score": int,
        "risk_level": str,
        "issues": [ { check, status, recommendation }, ... ],
        "error": None  # top-level error if validation fails
    }
    """
    # Server-side validation
    valid, error_msg = validate_url(url)
    if not valid:
        return {"error": error_msg, "code": "INVALID_URL"}

    # Run all checks independently — failures in one do not stop others
    info_result = gather_info(url)
    https_result = check_https(url)
    header_result = check_headers(url)
    ssl_result = check_ssl(url)

    # Compute score
    score_result = compute_score(https_result, header_result, ssl_result)

    return {
        "url": url,
        "info": info_result,
        "https": https_result,
        "headers": header_result,
        "ssl": ssl_result,
        "score": score_result["score"],
        "risk_level": score_result["risk_level"],
        "issues": score_result["issues"],
        "error": None,
    }
