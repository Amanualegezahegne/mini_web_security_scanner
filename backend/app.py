"""
app.py
Flask API server for the Mini Web Security Scanner.

Endpoints:
    GET  /               Serves the frontend UI
    POST /api/scan       { "url": "https://example.com" }
    GET  /api/health
"""

import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from scanner.scanner import run_scan
from scanner.validator import validate_url

# Resolve the frontend folder relative to this file
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
FRONTEND_DIR = os.path.abspath(FRONTEND_DIR)

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
CORS(app)


# ---------------------------------------------------------------------------
# Serve frontend
# ---------------------------------------------------------------------------

@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


# ---------------------------------------------------------------------------
# Scan endpoint
# ---------------------------------------------------------------------------

@app.post("/api/scan")
def scan():
    body = request.get_json(silent=True)

    if not body:
        return jsonify({"error": "Request body must be JSON", "code": "BAD_REQUEST"}), 400

    url = body.get("url", "")

    # Server-side validation (mirrors client-side rules)
    valid, error_msg = validate_url(url)
    if not valid:
        return jsonify({"error": error_msg, "code": "INVALID_URL"}), 400

    try:
        report = run_scan(url)
    except Exception as exc:  # noqa: BLE001
        app.logger.exception("Unhandled error during scan")
        return jsonify({
            "error": "An unexpected error occurred while processing the scan.",
            "code": "INTERNAL_ERROR",
        }), 500

    return jsonify(report), 200


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
