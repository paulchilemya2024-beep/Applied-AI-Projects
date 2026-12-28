import json
import os


PROJECT_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Provenance-Guard")
LOG_FILE = os.path.join(PROJECT_ROOT, "audit_log.json")


def read_log():
    if not os.path.exists(LOG_FILE):
        return []

    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            return json.loads(content)  # converts json into python list
    except (json.JSONDecodeError, ValueError):
        return []


def write_log(entry=None):
    # adds a new entry to our log file or writes an updated list back to disk
    entries = read_log()

    if entry is None:
        payload = entries
    elif isinstance(entry, list):
        payload = entry
    elif isinstance(entry, dict):
        payload = entries + [entry]
    else:
        return

    os.makedirs(PROJECT_ROOT, exist_ok=True)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        # converts python list to json