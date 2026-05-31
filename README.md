# Mini Web Security Scanner

A semester project web application that analyzes a target website for common security issues and produces a scored security report.

## Features

- **Website Info Gathering** — domain, IP address, HTTP status, server software
- **HTTPS Check** — detects HTTPS, HTTP→HTTPS redirects, or no HTTPS
- **Security Header Analysis** — CSP, X-Frame-Options, HSTS, X-Content-Type-Options
- **SSL Certificate Check** — validity, expiry, days remaining, hostname mismatch
- **Security Score** — 0–100 score with High / Medium / Low risk classification
- **Recommendations** — per-issue remediation guidance

## Project Structure

```
security project/
├── frontend/
│   ├── index.html       # UI
│   ├── style.css        # Styles
│   └── script.js        # Client-side validation + API calls + report rendering
│
├── backend/
│   ├── app.py           # Flask API server (POST /api/scan, GET /api/health)
│   ├── requirements.txt # Python dependencies
│   └── scanner/
│       ├── __init__.py
│       ├── scanner.py       # Orchestrator — runs all checks
│       ├── validator.py     # URL validation (shared by API + scanner)
│       ├── info_scanner.py  # DNS + HTTP info gathering
│       ├── https_scanner.py # HTTPS / redirect detection
│       ├── header_scanner.py# Security header analysis
│       ├── ssl_scanner.py   # SSL/TLS certificate inspection
│       └── score_engine.py  # Score calculation + risk classification
│
└── README.md
```

## Setup & Run

### 1. Install Python dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the backend

```bash
cd backend
python app.py
```

The API will be available at `http://localhost:5000`.

### 3. Open the frontend

Open `frontend/index.html` directly in your browser, or serve it with any static file server:

```bash
# Python built-in server (from the frontend folder)
cd frontend
python -m http.server 8080
```

Then visit `http://localhost:8080`.

## API

### `POST /api/scan`

**Request body:**
```json
{ "url": "https://example.com" }
```

**Response (200):**
```json
{
  "url": "https://example.com",
  "score": 75,
  "risk_level": "Medium Risk",
  "info": { "domain": "...", "ip_addresses": [...], "status_code": 200, "server": "nginx" },
  "https": { "status": "HTTPS Enabled", "pass": true },
  "headers": { "headers": [...] },
  "ssl": { "status": "Valid", "expires_on": "2026-01-01", "days_remaining": 180, ... },
  "issues": [{ "check": "CSP", "status": "missing", "recommendation": "..." }]
}
```

**Error (400):**
```json
{ "error": "Please enter a valid URL starting with http:// or https://", "code": "INVALID_URL" }
```

## Security Score Breakdown

| Check                     | Points |
|---------------------------|--------|
| HTTPS Enabled / Redirects | 20     |
| Content-Security-Policy   | 15     |
| X-Frame-Options           | 15     |
| Strict-Transport-Security | 15     |
| X-Content-Type-Options    | 15     |
| SSL Certificate Valid     | 20     |
| **Total**                 | **100**|

| Score   | Risk Level  |
|---------|-------------|
| 0–39    | High Risk   |
| 40–69   | Medium Risk |
| 70–100  | Low Risk    |
