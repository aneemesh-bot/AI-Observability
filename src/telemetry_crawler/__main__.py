"""Allow running with: python3 -m src.telemetry_crawler.service"""
from src.telemetry_crawler.service import app
import os

if __name__ == '__main__':
    port = int(os.environ.get('TELEMETRY_PORT', 5004))
    app.run(host='0.0.0.0', port=port)
