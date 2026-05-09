"""Allow running with: python3 -m src.agency_controller.service"""
from src.agency_controller.service import app
import os

if __name__ == '__main__':
    port = int(os.environ.get('AGENCY_PORT', 5003))
    app.run(host='0.0.0.0', port=port)
