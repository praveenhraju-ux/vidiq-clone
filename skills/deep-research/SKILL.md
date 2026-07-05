---
name: deep-research
description: Deep research with NotebookLM for YouTube content planning. Builds one NotebookLM notebook per topic (e.g. "Topic - Elden Ring" when the user starts streaming a new game) plus a permanent "YouTube Research Brain" notebook, feeds them sources, asks them questions, and combines the answers into a content strategy. Use whenever the user mentions NotebookLM, says "research this game/topic", is starting content on something new, wants lore/background/facts gathered for a video or stream, or asks a strategy question that their saved research could answer.
---

# Deep Research (NotebookLM brain)

Bridge script: `../_youtube-toolkit/notebooklm_bridge.py`. Run from inside the
toolkit folder. Requires one-time setup: `pip install "notebooklm-py[browser]"`
then `notebooklm login` (see SETUP.md). If the script returns an install/auth
error, help with setup instead of retrying.

## The two-notebook model

- **"YouTube Research Brain"** — one permanent notebook holding evergreen
  strategy sources: algorithm guides, the user's niche notes, competitor
  breakdowns filed over time. It answers "how should I approach X on YouTube".
- **"Topic - <name>"** — one notebook per topic/game/series. Created the moment
  the user starts something new (e.g. streaming Elden Ring), filled with topic
  sources: wikis, patch notes, top YouTube videos on it, guides. It answers
  "what should I know/cover about this topic".

Claude's job is to be the router: research questions go to the topic notebook,
strategy questions to the Brain, and most real questions need both — ask both,
then combine into one answer. The one-shot command does exactly this:

```bash
python notebooklm_bridge.py research "Elden Ring" \
  --sources "https://eldenring.wiki.fextralife.com/..." "https://youtube.com/watch?v=..." \
  --question "What should a new streamer cover in their first 5 streams?"
```
It creates/reuses "Topic - Elden Ring", adds the sources, asks the topic
notebook, asks the Brain the same question (YouTube-angled), and returns both
answers. Merge them yourself into one recommendation — the topic answer gives
the WHAT, the Brain gives the HOW.

## Finding good sources to feed it

Before adding sources, find them: use `yt_api.py search "<topic>" --order
viewCount` for the top videos (YouTube URLs can be added directly as
NotebookLM sources — transcripts included), and web search for wikis/guides.
5-10 quality sources beat 30 mediocre ones.

## Other commands

```bash
python notebooklm_bridge.py list                        # all notebooks
python notebooklm_bridge.py ensure "YouTube Research Brain"
python notebooklm_bridge.py add "YouTube Research Brain" <url> ...   # file evergreen sources
python notebooklm_bridge.py ask "Topic - Elden Ring" "question"
```

## Notes

- First time a user uses this, check the Brain notebook exists (`list`); if
  not, create it and offer to seed it with a few solid YouTube-strategy sources.
- notebooklm-py rides undocumented Google APIs — if a call fails oddly, say so
  plainly and suggest `notebooklm login` or a library update, don't loop.
- Keep notebook names exactly in the "Topic - <name>" format so they're
  findable later.
