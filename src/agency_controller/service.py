"""
Agency Controller Microservice - REST API wrapper around controller.py
Exposes POST /evaluate for the Go proxy gateway to call.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from flask import Flask, request, jsonify
from src.agency_controller.controller import AgencyController

app = Flask(__name__)
controller = AgencyController()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "service": "agency_controller"})

@app.route('/evaluate', methods=['POST'])
def evaluate():
    data = request.get_json()
    if not data or 'user_identity' not in data:
        return jsonify({"error": "Missing 'user_identity' field"}), 400

    user_identity = data['user_identity']
    context = data.get('context', [])
    requested_action = data.get('requested_action', None)

    permitted_context = controller.minimize_context(user_identity, context)
    action_authorized = True
    if requested_action:
        action_authorized = controller.validate_action(user_identity, requested_action)

    return jsonify({
        "permitted_context": permitted_context,
        "action_authorized": action_authorized
    })

if __name__ == '__main__':
    port = int(os.environ.get('AGENCY_PORT', 5003))
    print(f"[Agency Controller] Listening on port {port}")
    app.run(host='0.0.0.0', port=port)
