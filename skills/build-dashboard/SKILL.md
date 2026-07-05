---
name: build-dashboard
description: Build or refresh the live YouTube research dashboard — a single HTML page showing tracked competitor channels, trending videos, and a tag/keyword search box with live data. Use whenever the user asks for their dashboard, wants to "see the numbers", adds/removes tracked channels, or after changing config.json. Also use to first-time-generate the dashboard during setup.
---

# Build Dashboard

Builder: `../_youtube-toolkit/dashboard_builder.py`. Run from inside the
toolkit folder:

```bash
python dashboard_builder.py youtube_dashboard.html
```

The output is one self-contained HTML file that fetches **live** data from the
YouTube API in the browser every time it's opened — no rebuild needed for
fresh numbers. Rebuild only when config changes (new API key, competitors
added/removed, region change).

## Workflow

1. If the user wants channels added/removed, edit `config.json` →
   `competitors` first (handles like "@MrBeast" or channel IDs both work).
2. Run the builder. It prints JSON confirming the output path and whether an
   API key was embedded.
3. Deliver the file to the user. In Cowork: send it AND persist it as an
   artifact (id `youtube-dashboard`; update the existing artifact rather than
   creating a duplicate if it already exists). In local Claude Code: write it
   somewhere handy and tell the user to open it in their browser.

## Notes

- The API key is embedded in the HTML (that's how the live fetch works —
  YouTube Data keys only read public data). Warn the user not to share the
  file publicly, or to restrict the key in Google Cloud Console if they do.
- If the dashboard shows quota errors, that's the 10k units/day free limit;
  it resets at midnight Pacific time.
- Feature requests ("add a best-time-to-upload panel") mean editing
  `dashboard_template.html` and rebuilding — the template is plain
  HTML/CSS/JS, no build step.
