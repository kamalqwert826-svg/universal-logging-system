
import requests
from datetime import datetime
import socket
import os


# Central API URL 
API_URL = "http://127.0.0.1:8000/logs"

# Server and module information
SERVER_NAME = socket.gethostname()
MODULE_NAME = os.path.basename(__file__).replace(".py", "")

def api_log(level, message, module=None):
    """
    Send a log message to the central API.
    level: INFO / DEBUG / WARNING / ERROR
    message: log message text
    module: optional, override module name
    """
    payload = {
        "timestamp": datetime.now().isoformat(),
        "level": level,
        "module": module or MODULE_NAME,
        "server": SERVER_NAME,
        "message": message
    }
    try:
        requests.post(API_URL, json=payload)
    except Exception as e:
        print(f"Failed to send log to API: {e}")  # fallback if API fails
