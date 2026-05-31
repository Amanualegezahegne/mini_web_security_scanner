"""
generate_doc.py
Run this script to produce the presentation Word document.

Usage:
    pip install python-docx
    python generate_doc.py
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


# ── helpers ───────────────────────────────────────────────────────────────────

def set_heading(doc, text, level=1, color=None):
    h = doc.add_heading(text, level=level)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if color:
        for run in h.runs:
            run.font.color.rgb = RGBColor(*color)
    return h


def add_paragraph(doc, text, bold=False, italic=False, size=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(text, style="List Bullet")
    return p


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        run = hdr_cells[i].paragraphs[0].runs[0]
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        tc = hdr_cells[i]._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "1F3864")
        tcPr.append(shd)

    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        for c_idx, cell_text in enumerate(row):
            row_cells[c_idx].text = cell_text

    return table


def page_break(doc):
    doc.add_page_break()


# ── build document ────────────────────────────────────────────────────────────

doc = Document()

# ── Title page ────────────────────────────────────────────────────────────────
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("Mini Web Security Scanner")
run.bold = True
run.font.size = Pt(28)
run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

doc.add_paragraph()
sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.add_run("Semester Project — Cybersecurity").font.size = Pt(14)

doc.add_paragraph()
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = info.add_run(
    "A web application that analyzes websites for common security vulnerabilities\n"
    "and produces a scored security report with actionable recommendations."
)
r.italic = True

page_break(doc)

# ── 1. Project Overview ───────────────────────────────────────────────────────
set_heading(doc, "1. Project Overview", level=1, color=(0x1F, 0x38, 0x64))
add_paragraph(doc,
    "The Mini Web Security Scanner is a full-stack web application that allows a user "
    "to enter any public website URL and receive an instant security analysis. "
    "The system performs automated checks and generates a scored report with "
    "recommendations — demonstrating core cybersecurity principles in a practical, "
    "legal, and presentable way."
)

doc.add_paragraph()
set_heading(doc, "Objectives", level=2)
for obj in [
    "Demonstrate real-world cybersecurity concepts (HTTPS, SSL/TLS, security headers)",
    "Build a working full-stack application (Python backend + HTML/CSS/JS frontend)",
    "Produce a scored security report with actionable remediation guidance",
    "Apply concepts: Confidentiality, Integrity, Availability, Authentication",
]:
    add_bullet(doc, obj)

page_break(doc)

# ── 2. Technology Stack ───────────────────────────────────────────────────────
set_heading(doc, "2. Technology Stack", level=1, color=(0x1F, 0x38, 0x64))
add_table(doc,
    ["Layer", "Technology", "Purpose"],
    [
        ["Frontend", "HTML5 / CSS3 / JavaScript",  "User interface, URL input, report display"],
        ["Backend",  "Python 3 + Flask",            "REST API, scan orchestration"],
        ["Scanner",  "Python stdlib (ssl, socket)", "TLS certificate inspection"],
        ["HTTP",     "requests library",            "HTTP requests, header analysis"],
        ["CORS",     "flask-cors",                  "Allow frontend to call the API"],
    ]
)

page_break(doc)

# ── 3. System Architecture ────────────────────────────────────────────────────
set_heading(doc, "3. System Architecture", level=1, color=(0x1F, 0x38, 0x64))
add_paragraph(doc, "Request flow:")
for step in [
    "User enters a URL in the browser (Frontend)",
    "Frontend validates the URL client-side (scheme, hostname, max length)",
    "Frontend sends POST /api/scan to the Flask API",
    "API re-validates the URL server-side",
    "Scanner Engine runs all checks against the target website",
    "Results are assembled into a Security Report JSON object",
    "Frontend renders the report: score, headers, SSL, issues, recommendations",
]:
    add_bullet(doc, step)

doc.add_paragraph()
set_heading(doc, "Project Folder Structure", level=2)
add_paragraph(doc,
    "security-project/\n"
    "├── frontend/\n"
    "│   ├── index.html        (UI)\n"
    "│   ├── style.css         (Dark-theme styles)\n"
    "│   └── script.js         (Validation + API calls + rendering)\n"
    "├── backend/\n"
    "│   ├── app.py            (Flask API server)\n"
    "│   ├── requirements.txt\n"
    "│   └── scanner/\n"
    "│       ├── scanner.py        (Orchestrator)\n"
    "│       ├── validator.py      (URL validation)\n"
    "│       ├── info_scanner.py   (DNS + HTTP info)\n"
    "│       ├── https_scanner.py  (HTTPS / redirect check)\n"
    "│       ├── header_scanner.py (Security header analysis)\n"
    "│       ├── ssl_scanner.py    (TLS certificate inspection)\n"
    "│       └── score_engine.py   (Score + risk classification)\n"
    "└── README.md",
    size=10
)

page_break(doc)

# ── 4. Features ───────────────────────────────────────────────────────────────
set_heading(doc, "4. Features", level=1, color=(0x1F, 0x38, 0x64))

features = [
    ("4.1  URL Input & Validation",
     "The user enters a URL (e.g. https://example.com). Both the frontend and the "
     "backend validate the URL for correct scheme (http/https), non-empty hostname, "
     "and a maximum length of 2048 characters. Invalid input is rejected with a "
     "descriptive error message before any network request is made."),

    ("4.2  Website Information Gathering",
     "The scanner resolves the domain to its IP address(es) via DNS, sends an HTTP "
     "GET request, and records the response status code and the Server header value.\n\n"
     "Example output:\n"
     "  Domain: example.com\n"
     "  IP: 93.184.216.34\n"
     "  Status: 200 OK\n"
     "  Server: nginx"),

    ("4.3  HTTPS Check",
     "Determines whether the site uses HTTPS natively, redirects from HTTP to HTTPS "
     "(301/302/307/308), or does not support HTTPS at all.\n\n"
     "  PASS:  HTTPS Enabled\n"
     "  PASS:  Redirects to HTTPS\n"
     "  FAIL:  HTTPS Not Enabled"),

    ("4.4  Security Header Analysis",
     "Checks for four critical HTTP response headers:\n\n"
     "  Content-Security-Policy   — prevents XSS attacks\n"
     "  X-Frame-Options           — prevents clickjacking\n"
     "  Strict-Transport-Security — forces HTTPS\n"
     "  X-Content-Type-Options    — prevents MIME sniffing\n\n"
     "Each header is shown as present, missing, or unavailable."),

    ("4.5  SSL Certificate Check",
     "Establishes a TLS connection and inspects the certificate:\n\n"
     "  Subject (Common Name), Issuer\n"
     "  Expiration date and days remaining\n"
     "  Status: Valid / Expiring Soon (30 days or less) / Expired\n"
     "  Hostname mismatch detection"),

    ("4.6  Security Score & Risk Report",
     "Computes a score from 0 to 100 based on passed checks:\n\n"
     "  HTTPS Enabled / Redirect    20 pts\n"
     "  Content-Security-Policy     15 pts\n"
     "  X-Frame-Options             15 pts\n"
     "  Strict-Transport-Security   15 pts\n"
     "  X-Content-Type-Options      15 pts\n"
     "  SSL Certificate Valid       20 pts\n\n"
     "Risk classification:\n"
     "  0  to 39   High Risk\n"
     "  40 to 69   Medium Risk\n"
     "  70 to 100  Low Risk\n\n"
     "Each failed check includes a specific remediation recommendation."),
]

for title_text, body_text in features:
    set_heading(doc, title_text, level=2)
    add_paragraph(doc, body_text, size=11)
    doc.add_paragraph()

page_break(doc)

# ── 5. Security Concepts ──────────────────────────────────────────────────────
set_heading(doc, "5. Security Concepts Demonstrated", level=1, color=(0x1F, 0x38, 0x64))
add_table(doc,
    ["Concept", "How It Is Demonstrated"],
    [
        ["Confidentiality",        "HTTPS check ensures data in transit is encrypted"],
        ["Integrity",              "SSL certificate validation confirms the server identity"],
        ["Availability",           "Error handling ensures the scanner always returns a result"],
        ["Authentication",         "Hostname mismatch detection flags impersonation attempts"],
        ["HTTPS / SSL-TLS",        "Dedicated checks for protocol and certificate validity"],
        ["Security Headers",       "Four headers checked with descriptions of each attack prevented"],
        ["Vulnerability Assessment","Scored report with risk level and remediation guidance"],
    ]
)

page_break(doc)

# ── 6. API Reference ──────────────────────────────────────────────────────────
set_heading(doc, "6. API Reference", level=1, color=(0x1F, 0x38, 0x64))

set_heading(doc, "POST /api/scan", level=2)
add_paragraph(doc, "Request body (JSON):", bold=True)
add_paragraph(doc, '  { "url": "https://example.com" }', size=10)

doc.add_paragraph()
add_paragraph(doc, "Success response (HTTP 200):", bold=True)
add_paragraph(doc,
    '  {\n'
    '    "url": "https://example.com",\n'
    '    "score": 75,\n'
    '    "risk_level": "Medium Risk",\n'
    '    "info":    { "domain": "...", "ip_addresses": [...], "status_code": 200 },\n'
    '    "https":   { "status": "HTTPS Enabled", "pass": true },\n'
    '    "headers": { "headers": [ { "name": "...", "status": "present" } ] },\n'
    '    "ssl":     { "status": "Valid", "expires_on": "2026-01-01", "days_remaining": 180 },\n'
    '    "issues":  [ { "check": "CSP", "status": "missing", "recommendation": "..." } ]\n'
    '  }',
    size=10
)

doc.add_paragraph()
add_paragraph(doc, "Error response (HTTP 400):", bold=True)
add_paragraph(doc,
    '  { "error": "Please enter a valid URL starting with http:// or https://", "code": "INVALID_URL" }',
    size=10
)

page_break(doc)

# ── 7. How to Run ─────────────────────────────────────────────────────────────
set_heading(doc, "7. How to Run the Project", level=1, color=(0x1F, 0x38, 0x64))

steps = [
    ("Step 1 — Install Python dependencies",
     "cd backend\npip install -r requirements.txt"),
    ("Step 2 — Start the backend server",
     "python app.py\nServer starts at http://127.0.0.1:5000"),
    ("Step 3 — Open the application",
     "Visit http://127.0.0.1:5000 in your browser"),
    ("Step 4 — Run a scan",
     "Enter any public URL (e.g. https://google.com) and click Scan"),
]

for step_title, step_body in steps:
    set_heading(doc, step_title, level=2)
    add_paragraph(doc, step_body, size=10)
    doc.add_paragraph()

page_break(doc)

# ── 8. Conclusion ─────────────────────────────────────────────────────────────
set_heading(doc, "8. Conclusion", level=1, color=(0x1F, 0x38, 0x64))
add_paragraph(doc,
    "The Mini Web Security Scanner successfully demonstrates practical cybersecurity "
    "concepts through a working full-stack application. It covers HTTPS enforcement, "
    "TLS certificate inspection, HTTP security header analysis, and risk scoring — "
    "all legally testable on any public website."
)
doc.add_paragraph()
add_paragraph(doc,
    "The project bridges theory and practice: each scan result maps directly to a "
    "security concept while the scored report gives users clear, actionable guidance "
    "to improve their website's security posture."
)
doc.add_paragraph()
add_paragraph(doc, "Possible future extensions:", bold=True)
for ext in [
    "Port scanner module (with user consent)",
    "Scan history stored in a database",
    "PDF report export",
    "User authentication and saved reports dashboard",
    "Scheduled scans with email alerts",
]:
    add_bullet(doc, ext)

# ── Save ──────────────────────────────────────────────────────────────────────
output_path = r"C:\Users\Hp\Desktop\security project\Mini_Web_Security_Scanner_Presentation.docx"
doc.save(output_path)
print(f"\nDocument saved successfully to:\n{output_path}")
