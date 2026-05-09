"""
DLP Engine Microservice - REST API wrapper around engine.py
Exposes POST /redact for the Go proxy gateway to call.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from flask import Flask, request, jsonify
from src.dlp_engine.engine import DLPEngine

app = Flask(__name__)
engine = DLPEngine()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "service": "dlp_engine"})

@app.route('/redact', methods=['POST'])
def redact():
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    sanitized_text, detected_entities = engine.redact(data['text'])
    return jsonify({
        "sanitized_text": sanitized_text,
        "detected_entities": detected_entities,
        "redaction_applied": len(detected_entities) > 0
    })

if __name__ == '__main__':
    port = int(os.environ.get('DLP_PORT', 5001))
    print(f"[DLP Engine] Listening on port {port}")
    app.run(host='0.0.0.0', port=port)
