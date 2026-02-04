import os
import json

CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "scraper_config.json")

DEFAULT_CONFIG = {
    "target_url": "",
    "email_to": "",
    "email_from": "",
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "smtp_user": "",
    "smtp_password": "",
    "schedule_day": "monday",
    "schedule_hour": 9,
    "schedule_minute": 0,
    "heading_tags": ["h1", "h2", "h3", "h4", "h5", "h6"],
    "custom_categories": {},
}


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        config = {**DEFAULT_CONFIG, **saved}
        return config
    return dict(DEFAULT_CONFIG)


def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
