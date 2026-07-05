# vidiq-clone (Claude Code plugin)

A vidIQ-style YouTube research toolkit for Claude Code — packaged as one
installable plugin. Bundles 5 skills plus a shared Python toolkit.

## The 5 skills (plain-English names)

| Skill | What it does | Say things like |
|---|---|---|
| **find-tags** | See any video's hidden tags, keyword ideas, SEO score /100 | "show me the tags of this video", "score my title" |
| **check-competitors** | Channel stats, comparisons, what's working, comment analysis | "how is @penguinz0 doing?", "compare me with X" |
| **video-ideas** | Data-backed video/stream ideas, titles, descriptions, hooks | "what should I make this week?" |
| **deep-research** | NotebookLM: one notebook per topic + a permanent "YouTube Research Brain" | "I'm starting Elden Ring streams, research it" |
| **build-dashboard** | Builds the live HTML dashboard | "rebuild my dashboard", "track this channel" |

## Install on any computer

### Option A — from a git repo (best for multiple machines)
Push this `vidiq-plugin` folder to a git repo once, then on any machine:
```
/plugin marketplace add <your-git-url>
/plugin install vidiq-clone@vidiq-clone-marketplace
```
To update everywhere later: push changes, then `/plugin marketplace update`.

### Option B — local folder
Copy this `vidiq-plugin` folder to the machine, then:
```
/plugin marketplace add /path/to/vidiq-plugin
/plugin install vidiq-clone@vidiq-clone-marketplace
```

## One-time setup (per machine)

See `SETUP.md` for the full walkthrough. Short version:
1. Free YouTube Data API v3 key → copy `skills/_youtube-toolkit/config.example.json`
   to `config.json` and paste the key in (also set `competitors`, `region`).
2. For deep-research only: `pip install "notebooklm-py[browser]"` then `notebooklm login`.
3. Ask Claude "build my dashboard".

Requirements: Python 3.9+ (YouTube side is standard-library only). Keep
`config.json` private — it holds your API key, so it's git-ignored.

## Layout

```
vidiq-plugin/
├── .claude-plugin/
│   ├── plugin.json          plugin manifest
│   └── marketplace.json     lets you install by git URL / local path
├── skills/
│   ├── find-tags/SKILL.md
│   ├── check-competitors/SKILL.md
│   ├── video-ideas/SKILL.md
│   ├── deep-research/SKILL.md
│   ├── build-dashboard/SKILL.md
│   └── _youtube-toolkit/     shared engine (all skills use ../_youtube-toolkit)
├── SETUP.md
└── README.md
```
