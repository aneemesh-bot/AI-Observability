"""
Validation Agent Microservice - REST API wrapper around agent.py
Exposes POST /validate for the Go proxy gateway to call.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from flask import Flask, request, jsonify
from src.validation_agent.agent import ValidationAgent

app = Flask(__name__)
agent = ValidationAgent()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "service": "validation_agent"})

@app.route('/validate', methods=['POST'])
def validate():
    data = request.get_json()
    if not data or 'prompt' not in data:
        return jsonify({"error": "Missing 'prompt' field"}), 400

    result = agent.validate(data['prompt'])
    return jsonify(result)

if __name__ == '__main__':
    port = int(os.environ.get('VALIDATION_PORT', 5002))
    print(f"[Validation Agent] Listening on port {port}")
    app.run(host='0.0.0.0', port=port)
