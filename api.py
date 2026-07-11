from flask import Blueprint, request, jsonify, Response
import json

api = Blueprint('api', __name__, url_prefix='/api')


def ok(data=None, meta=None):
    return jsonify({"success": True, "data": data or {}, "meta": meta or {}})


@api.route('/check_link', methods=['POST'])
def check_link():
    body = request.get_json(force=True, silent=True) or {}
    url = body.get('url', '').strip()
    if not url:
        return jsonify({"success": False, "error": "url is required"}), 400

    # Placeholder: integrate existing VirusTotal quick-check module
    from detector.milicious_link_detector import scan_url_with_virustotal
    stats = scan_url_with_virustotal(url)
    verdict = 'clean'
    if stats.get('malicious', 0) > 0:
        verdict = 'phishing'
    elif stats.get('suspicious', 0) > 0:
        verdict = 'suspicious'
    return ok({"verdict": verdict, "stats": stats, "redirect_chain": []})


@api.route('/domains', methods=['GET'])
def list_domains():
    # Placeholder for future MySQL models: returns empty list for now
    live = request.args.get('live')
    return ok({"items": [], "live": live})


@api.route('/snapshots/scan', methods=['POST'])
def scan_snapshot():
    body = request.get_json(force=True, silent=True) or {}
    domain = body.get('domain', '').strip()
    mode = body.get('mode', 'normal')
    if not domain:
        return jsonify({"success": False, "error": "domain is required"}), 400
    # Placeholder: enqueue job and return scan id
    scan_id = 1
    return ok({}, {"scan_id": scan_id, "queued": True})


@api.route('/scans/<int:scan_id>/events', methods=['GET'])
def scan_events(scan_id: int):
    def event_stream():
        yield f"data: {json.dumps({'status': 'queued', 'scan_id': scan_id})}\n\n"
    return Response(event_stream(), mimetype='text/event-stream')


