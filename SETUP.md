# YouTube Research Skills — Setup

A vidIQ-style toolkit made of 5 easy skills + a live dashboard, with NotebookLM
as the deep-research brain. Works in Cowork (this folder is already connected)
and in Claude Code in your terminal.

## The 5 skills (plain-English names)

| Skill | What it does | Say things like |
|---|---|---|
| **find-tags** | See any video's hidden tags, keyword ideas, SEO score /100 | "show me the tags of this video", "score my title" |
| **check-competitors** | Channel stats, comparisons, what's working, comment analysis | "how is @penguinz0 doing?", "compare me with X" |
| **video-ideas** | Data-backed video/stream ideas, titles, descriptions, hooks | "what should I make a video on this week?" |
| **deep-research** | NotebookLM notebooks: one per topic + a permanent "YouTube Research Brain" | "I'm starting Elden Ring streams, research it" |
| **build-dashboard** | Regenerates the live HTML dashboard | "rebuild my dashboard", "track this channel" |

## One-time setup (10 minutes)

### 1. YouTube API key (free)
1. Go to https://console.cloud.google.com → create a project (any name).
2. "APIs & Services" → "Library" → search **YouTube Data API v3** → Enable.
3. "Credentials" → "Create credentials" → **API key**. Copy it.
4. Copy `_youtube-toolkit/config.example.json` to `_youtube-toolkit/config.json`
   and paste the key into `youtube_api_key`. Fill in `my_channel`,
   `competitors`, and `region` (e.g. "IN", "US") while you're there.

Free quota: 10,000 units/day (a search costs ~100, lookups ~1-3). Plenty for
daily personal use.

### 2. NotebookLM (for deep-research only; skip if not using it yet)
On the machine where the skill will run:
```bash
pip install "notebooklm-py[browser]"
notebooklm login          # opens a browser — sign in to your Google account
notebooklm auth check     # should say you're logged in
```
The login session lasts a while but will occasionally expire — rerun
`notebooklm login` when the deep-research skill reports an auth error.
Note: notebooklm-py is unofficial and uses undocumented Google APIs; it's fine
for personal use but can break temporarily when Google changes things.

### 3. First dashboard
Ask Claude: "build my dashboard". You'll get `youtube_dashboard.html` — a
single file that shows live competitor stats, gaming trends, and a tag/keyword
search box every time you open it. It only needs rebuilding when you change
config.json.

## Using in Claude Code (terminal) — local version

Copy ALL the folders in here (the 5 skill folders **and** `_youtube-toolkit`,
which they share) into your personal skills folder:

```powershell
# Windows PowerShell
Copy-Item -Recurse "C:\Users\prajw\Claude\Projects\Vidiq clone\*" "$env:USERPROFILE\.claude\skills\"
```
```bash
# macOS / Linux
cp -r "/path/to/Vidiq clone/"* ~/.claude/skills/
```

Then in any terminal: `claude` → "show me the tags of <url>" and the skills
trigger automatically. The `_youtube-toolkit` folder must sit next to the
skill folders — each skill finds it at `../_youtube-toolkit`.

Requirements on the local machine: Python 3.9+ (no packages needed for the
YouTube side — standard library only; NotebookLM needs `notebooklm-py`).

## Files

```
find-tags/ check-competitors/ video-ideas/ deep-research/ build-dashboard/
    each: SKILL.md
_youtube-toolkit/
    config.example.json   → copy to config.json and fill in
    config.py             shared config loader
    yt_api.py             YouTube Data API engine (video/channel/search/suggest/trending/comments/compare)
    seo_score.py           vidIQ-style SEO scorer with fixes
    notebooklm_bridge.py   NotebookLM notebooks (topic + Research Brain)
    dashboard_builder.py   builds the live dashboard from the template
    dashboard_template.html
SETUP.md                  this file
```

Keep `config.json` private — it holds your API key. Don't commit it to a
public repo or share the built dashboard publicly without restricting the key.
