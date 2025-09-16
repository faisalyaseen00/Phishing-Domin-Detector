from flask import Flask, render_template, request, send_file
from detector.core import run_detector

import os
import json
from database import init_db
init_db()
app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    results = []
    report_path = ""
    keyword = ""

    if request.method == "POST":
        domain = request.form["domain"]
        keyword = request.form["keyword"]
        report_path, results, _ = run_detector(domain, keyword)

    return render_template("index.html", results=results, keyword=keyword, report=report_path)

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
        return render_template("result.html", loading=True)

    # Clean similarity values
    for res in results:
        sim = res.get("similarity", [0])
        if isinstance(sim, list):
            res["similarity"] = sim[0] if sim else 0

    # Pick most suspicious domain
    suspected = max(results, key=lambda x: float(x.get("similarity", 0)))
    score = float(suspected.get("similarity", 0))

    # Threat decision
    if score >= 80:
        status = "phishing"
    elif score >= 60:
        status = "suspicious"
    else:
        status = "safe"

    return render_template(
        "result.html",
        loading=False,
        status=status,
        results=results,
        keyword=keyword
    )



@app.route("/download")
def download_report():
    path = "phishing_report.csv"
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    return "Report not found", 404

if __name__ == "__main__":
    app.run(debug=True)
