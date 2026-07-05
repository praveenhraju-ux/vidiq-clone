"""Build the live dashboard HTML from the template + config.json.

Usage:
  python dashboard_builder.py [output_path]      # default: ./youtube_dashboard.html

Injects the API key, competitor list, and region into dashboard_template.html.
The finished file is fully self-contained: it fetches live data from the
YouTube API in the browser, so it stays current every time it's opened.

Note: the API key is embedded in the HTML. YouTube Data API keys are
browser-safe by design (they only read public data), but the user can
restrict the key to their own use in Google Cloud Console if sharing the file.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from config import TOOLKIT_DIR, get_config


def build(output_path=None):
    cfg = get_config()
    template = (TOOLKIT_DIR / "dashboard_template.html").read_text(encoding="utf-8")
    html = (template
            .replace("__API_KEY__", cfg.get("youtube_api_key", ""))
            .replace("__COMPETITORS__", json.dumps(cfg.get("competitors", [])))
            .replace("__REGION__", cfg.get("region", "IN"))
            .replace("__GENERATED_AT__",
                     datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")))
    out = Path(output_path or "youtube_dashboard.html")
    out.write_text(html, encoding="utf-8")
    print(json.dumps({"written": str(out.resolve()),
                      "competitors": cfg.get("competitors", []),
                      "has_api_key": bool(cfg.get("youtube_api_key"))}))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
