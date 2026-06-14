"""
resume-api/app.py
Flask API wrapper for resume_builder.py
Deploy on Render.com (free tier)

POST /generate-resume
  Header: X-API-Key: <your secret>
  Body (JSON):
    {
      "job_title":   "Senior SDET",
      "company":     "Modivcare",
      "summary":     "9+ years QA/SDET...",
      "skills":      [["Test Automation:", "Playwright, Selenium..."], ["CI/CD:", "Jenkins..."]],
      "ss_bullets":  ["Built <b>Playwright</b> suites...", "Led Jenkins pipelines..."],
      "cog_bullets": ["Developed Selenium frameworks...", "Adapted to 4+ domains..."],
      "note":        "Why Modivcare: ..."
    }
  Returns: PDF binary (application/pdf)
"""

import io
import os
import tempfile
from flask import Flask, request, jsonify, send_file
from resume_builder import build_resume

app = Flask(__name__)

API_KEY = os.environ.get("RESUME_API_KEY", "changeme")


def check_auth():
    return request.headers.get("X-API-Key") == API_KEY


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/generate-resume", methods=["POST"])
def generate_resume():
    if not check_auth():
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(force=True)

    required = ["job_title", "company", "summary", "skills", "ss_bullets", "cog_bullets", "note"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    with tempfile.TemporaryDirectory() as tmpdir:
        pdf_path = build_resume(
            job_title   = data["job_title"],
            company     = data["company"],
            summary     = data["summary"],
            skills_rows = data["skills"],
            ss_bullets  = data["ss_bullets"],
            cog_bullets = data["cog_bullets"],
            note_text   = data["note"],
            output_dir  = tmpdir,
        )

        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()

    filename = os.path.basename(pdf_path)
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
