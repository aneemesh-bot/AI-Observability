"""Allow running with: python3 -m src.dlp_engine.service"""
from src.dlp_engine.service import app
import os

if __name__ == '__main__':
    port = int(os.environ.get('DLP_PORT', 5001))
    app.run(host='0.0.0.0', port=port)
