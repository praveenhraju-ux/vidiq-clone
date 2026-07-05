"""Shared config for the YouTube toolkit.

Reads config.json sitting next to this file. Falls back to environment
variables (YT_API_KEY). Every script imports get_config() from here.
"""
import json
import os
from pathlib import Path

TOOLKIT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = TOOLKIT_DIR / "config.json"

DEFAULTS = {
    "youtube_api_key": "",
    "brain_notebook": "YouTube Research Brain",
    "my_channel": "",            # optional: your channel handle or ID
    "competitors": [],           # list of channel handles/IDs to track
    "region": "IN",              # default region for trending
    "dry_run": False,            # True = return canned sample data, no network
}


def get_config():
    cfg = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        try:
            cfg.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
        except json.JSONDecodeError as e:
            raise SystemExit(f"config.json is not valid JSON: {e}")
    env_key = os.environ.get("YT_API_KEY")
    if env_key:
        cfg["youtube_api_key"] = env_key
    return cfg


def require_api_key(cfg):
    if cfg.get("dry_run"):
        return "DRY_RUN"
    key = cfg.get("youtube_api_key", "")
    if not key:
        raise SystemExit(
            "No YouTube API key found. Add it to _youtube-toolkit/config.json "
            'as {"youtube_api_key": "..."} or set the YT_API_KEY environment '
            "variable. Get a free key at https://console.cloud.google.com "
            "(enable 'YouTube Data API v3'). See SETUP.md."
        )
    return key
