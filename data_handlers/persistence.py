# Data persistence
import json
import os


# Load user interactions from JSON file
def load_user_interactions(file_path):
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except:
            return []
    return []


# Save user interactions to JSON file
def save_user_interactions(interactions, file_path):
    os.makedirs('data', exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(interactions, f, indent=2)


# Load user perfume inventory from JSON file
def load_user_inventory(file_path):
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except:
            return []
    return []


# Save user perfume inventory to JSON file
def save_user_inventory(inventory, file_path):
    os.makedirs('data', exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(inventory, f, indent=2)


# Load perfume popularity rankings from JSON file
def load_perfume_rankings(file_path):
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}


# Save perfume popularity rankings to JSON file
def save_perfume_rankings(rankings, file_path):
    os.makedirs('data', exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(rankings, f, indent=2)
