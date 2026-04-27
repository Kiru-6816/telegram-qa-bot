TOKEN = "YOUR_BOT_TOKEN"
ADMIN_IDS = [123456789]  # Replace with actual admin IDs

import json

QUERIES_FILE = "queries.json"

# Load stored queries from file
def load_queries():
    try:
        with open(QUERIES_FILE, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

# Save queries to file
def save_queries():
    with open(QUERIES_FILE, "w") as file:
        json.dump(anonymous_queries, file, indent=4)

# Load existing queries if any
anonymous_queries = load_queries()

pending_admin_replies = {}  # Track admins waiting to reply to queries
pending_voice_reply = {}  # Track admins waiting to send voice replies