import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USER_PROFILE_PATH = os.path.join(BASE_DIR, "data", "user_profile.json")


def get_user_profile():
    if not os.path.exists(USER_PROFILE_PATH):
        return None
    with open(USER_PROFILE_PATH) as f:
        return json.load(f)


def save_user_profile(profile: dict):
    os.makedirs(os.path.dirname(USER_PROFILE_PATH), exist_ok=True)
    with open(USER_PROFILE_PATH, "w") as f:
        json.dump(profile, f, indent=2)


def create_default_profile():
    profile = {
        "user_id": "owner",
        "photo": None,
        "measurements": {
            "height": None,
            "weight": None,
            "body_type": None,
            "skin_tone": None,
            "waist": None,
            "hip": None,
            "shoulder": None,
        },
        "preferences": {
            "avoid": [],
            "favorite_colors": [],
            "style": None,
        },
        "last_updated": None,
    }
    save_user_profile(profile)
    return profile
