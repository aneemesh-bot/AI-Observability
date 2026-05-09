"""
Telemetry Crawler Microservice - REST API wrapper around crawler.py
Exposes POST /log and GET /events for audit inspection.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from flask import Flask, request, jsonify
from src.telemetry_crawler.crawler import TelemetryCrawler

app = Flask(__name__)
crawler = TelemetryCrawler()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "service": "telemetry_crawler"})

@app.route('/log', methods=['POST'])
def log_event():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400

    log_entry = crawler.log_event(
        event_id=data.get('event_id', 'unknown'),
        user_identity=data.get('user_identity', 'unknown'),
        ai_deployment_category=data.get('ai_deployment_category', 'Public AI'),
        ai_asset=data.get('ai_asset', 'Unknown'),
        endpoint_url=data.get('endpoint_url', ''),
        data_category_detected=data.get('data_category_detected', 'None'),
        sensitive_entities=data.get('sensitive_entities', []),
        vulnerabilities=data.get('vulnerabilities', []),
        risk_severity=data.get('risk_severity', 'Low'),
        action_taken=data.get('action_taken', 'Allowed'),
        dlp_redaction_applied=data.get('dlp_redaction_applied', False),
    )
    return jsonify({"accepted": True, "event": log_entry})

@app.route('/events', methods=['GET'])
def get_events():
    """Returns all collected telemetry events (in-memory for demo)."""
    limit = int(request.args.get('limit', 100))
    return jsonify({
        "total": len(crawler.logs),
        "events": crawler.logs[-limit:]
    })

if __name__ == '__main__':
    port = int(os.environ.get('TELEMETRY_PORT', 5004))
    print(f"[Telemetry Crawler] Listening on port {port}")
    app.run(host='0.0.0.0', port=port)
