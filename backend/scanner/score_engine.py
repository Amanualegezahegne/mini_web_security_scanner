"""
score_engine.py
Computes the Security_Score and risk level from individual scan results.
"""

# Point weights per check
WEIGHTS = {
    "https": 20,
    "csp": 15,
    "x_frame_options": 15,
    "hsts": 15,
    "x_content_type_options": 15,
    "ssl_valid": 20,
}

# Recommendations for each failing check
RECOMMENDATIONS = {
    "https": (
        "Enable HTTPS on your server and configure an automatic redirect from "
        "HTTP to HTTPS (HTTP 301). Obtain a free certificate from Let's Encrypt."
    ),
    "csp": (
        "Add a Content-Security-Policy header to your HTTP responses. "
        "Start with a restrictive policy such as: "
        "Content-Security-Policy: default-src 'self'"
    ),
    "x_frame_options": (
        "Add the X-Frame-Options header with value DENY or SAMEORIGIN to prevent "
        "your pages from being embedded in iframes on other domains."
    ),
    "hsts": (
        "Add the Strict-Transport-Security header to enforce HTTPS. "
        "Recommended value: Strict-Transport-Security: max-age=31536000; includeSubDomains"
    ),
    "x_content_type_options": (
        "Add the X-Content-Type-Options: nosniff header to prevent browsers from "
        "MIME-sniffing responses away from the declared content type."
    ),
    "ssl_valid": (
        "Renew your SSL/TLS certificate before it expires. "
        "Consider automating renewal with Certbot or a similar ACME client."
    ),
}


def compute_score(
    https_result: dict,
    header_result: dict,
    ssl_result: dict,
) -> dict:
    """
    Calculate the Security_Score and build the issues/recommendations list.

    Parameters
    ----------
    https_result  : output of https_scanner.check_https()
    header_result : output of header_scanner.check_headers()
    ssl_result    : output of ssl_scanner.check_ssl()

    Returns a dict with keys:
        score           -> int 0-100
        risk_level      -> "High Risk" | "Medium Risk" | "Low Risk"
        issues          -> list of {check, status, recommendation}
    """
    score = 0
    issues = []

    # --- HTTPS ---
    https_status = https_result.get("status")
    if https_status in ("HTTPS Enabled", "Redirects to HTTPS"):
        score += WEIGHTS["https"]
    else:
        issues.append({
            "check": "HTTPS",
            "status": "failed" if https_status == "HTTPS Not Enabled" else "error",
            "recommendation": RECOMMENDATIONS["https"],
        })

    # --- Security headers ---
    header_map = {
        "Content-Security-Policy": ("csp", "CSP (Content-Security-Policy)"),
        "X-Frame-Options": ("x_frame_options", "X-Frame-Options"),
        "Strict-Transport-Security": ("hsts", "HSTS (Strict-Transport-Security)"),
        "X-Content-Type-Options": ("x_content_type_options", "X-Content-Type-Options"),
    }

    for header_entry in header_result.get("headers", []):
        name = header_entry["name"]
        status = header_entry["status"]
        key, display_name = header_map[name]

        if status == "present":
            score += WEIGHTS[key]
        else:
            issues.append({
                "check": display_name,
                "status": "unavailable" if status == "unavailable" else "missing",
                "recommendation": RECOMMENDATIONS[key],
            })

    # --- SSL certificate ---
    ssl_status = ssl_result.get("status")
    if ssl_status == "Valid":
        score += WEIGHTS["ssl_valid"]
    elif ssl_status == "Not Applicable":
        pass  # HTTP URL — no points, no issue entry for SSL
    else:
        issues.append({
            "check": "SSL Certificate",
            "status": ssl_status.lower() if ssl_status else "error",
            "recommendation": RECOMMENDATIONS["ssl_valid"],
        })

    # Clamp to [0, 100]
    score = max(0, min(100, score))

    # Risk classification
    if score < 40:
        risk_level = "High Risk"
    elif score < 70:
        risk_level = "Medium Risk"
    else:
        risk_level = "Low Risk"

    return {
        "score": score,
        "risk_level": risk_level,
        "issues": issues,
    }
