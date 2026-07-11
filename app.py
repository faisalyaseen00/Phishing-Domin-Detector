from flask import Flask, render_template, request, send_file
from detector.core import run_detector
from detector.milicious_link_detector import scan_url_with_virustotal
from api import api as api_blueprint

import os
import json
from database import init_db
init_db()
app = Flask(__name__)
app.register_blueprint(api_blueprint)

@app.route("/", methods=["GET"])
def home():
    return render_template("home.html")


@app.route("/services", methods=["GET"])
def services():
    return render_template("services.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    # For now, show a static contact page; submission handling can be added later
    return render_template("contact.html")


@app.route("/phishing", methods=["GET"])
def phishing_detector():
    # Render the existing phishing domain detector form/page
    # The form posts to /result as before
    return render_template("index.html", results=[], keyword="", report="")

@app.route("/result", methods=["POST"])
def result():
    domain = request.form["domain"]
    keyword = request.form["keyword"]
    report_path, results = run_detector(domain, keyword)

    if isinstance(results, str):
        try:
            results = json.loads(results)
        except Exception:
            results = []

    if not results:
        return render_template("result.html", loading=True, scanned_domain=domain, keyword=keyword)

    # Clean similarity values
    for res in results:
        sim = res.get("similarity", [0])
        if isinstance(sim, list):
            res["similarity"] = sim[0] if sim else 0

    # Annotate status per row using new thresholds: safe <30, suspicious 30-65, phishing >65
    for res in results:
        s = float(res.get("similarity", 0))
        if s > 65:
            res["status"] = "phishing"
        elif s >= 30:
            res["status"] = "suspicious"
        else:
            res["status"] = "safe"

    # Pick most suspicious domain
    suspected = max(results, key=lambda x: float(x.get("similarity", 0)))
    score = float(suspected.get("similarity", 0))

    # Threat decision (new thresholds)
    if score > 65:
        status = "phishing"
    elif score >= 30:
        status = "suspicious"
    else:
        status = "safe"

    return render_template(
        "result.html",
        loading=False,
        status=status,
        results=results,
        keyword=keyword,
        scanned_domain=domain
    )



@app.route("/download")
def download_report():
    path = "phishing_report.csv"
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    return "Report not found", 404


@app.route("/malicious-link", methods=["GET", "POST"])
def malicious_link():
    vt_result = None
    error = None
    url = ""
    if request.method == "POST":
        url = request.form.get("url", "").strip()
        try:
            if url:
                vt_result = scan_url_with_virustotal(url)
        except Exception as e:
            error = str(e)
    return render_template("malicious_link.html", url=url, vt=vt_result, error=error)

if __name__ == "__main__":
    app.run(debug=True)
