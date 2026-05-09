"""Allow running with: python3 -m src.validation_agent.service"""
from src.validation_agent.service import app
import os

if __name__ == '__main__':
    port = int(os.environ.get('VALIDATION_PORT', 5002))
    app.run(host='0.0.0.0', port=port)
