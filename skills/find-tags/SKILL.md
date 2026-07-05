---
name: find-tags
description: See the hidden tags of any YouTube video, get keyword suggestions, and score a video's SEO (title, description, tags) like vidIQ does. Use this whenever the user pastes a YouTube link and asks about tags, keywords, SEO, "why does this video rank", how to optimize their own video's title/description/tags, or wants keyword ideas for a topic. Also use when they just say "check this video" with a YouTube URL.
---

# Find Tags (tag & keyword research)

Everything runs from the shared toolkit next to this skill: `../_youtube-toolkit/`.
All scripts print JSON. Run them with `python` from inside that folder (they
import each other), e.g. `cd <path-to>/_youtube-toolkit && python yt_api.py ...`.

## What you can do

**1. Show a video's tags** (the classic vidIQ trick):
```bash
python yt_api.py video "<video URL or ID>"
```
Returns title, stats, engagement rate, and the full `tags` list. Present tags
as a copy-friendly comma-separated line, plus a short read on which tags are
broad vs long-tail.

**2. Keyword ideas** (autocomplete — free, no quota cost):
```bash
python yt_api.py suggest "elden ring boss"
```
Run this 2-4 times with variations (add letters, question words: "how", "best")
to build a bigger idea list. Then check competition for the promising ones:
```bash
python yt_api.py search "keyword" --max 5 --order viewCount
```
Low top-result view counts + recent upload dates = easier keyword to win.

**3. SEO score** (0-100 with concrete fixes):
```bash
python seo_score.py --video "<url>" --keyword "main keyword"
# or for a draft that isn't uploaded yet:
python seo_score.py --title "..." --description "..." --tags "a,b,c" --keyword "..."
```
Always ask (or infer from context) the main keyword — without it the score is
partial. Explain every point lost in plain language and give the rewritten
title/description yourself; the script finds the problems, you write the fixes.

## Notes

- If the script exits complaining about the API key, walk the user through
  SETUP.md (sibling of the toolkit folder) instead of retrying.
- `suggest` needs no API key; prefer it when quota matters.
- When the user wants tag lists for THEIR new video: combine (a) tags from the
  top 3 ranking videos for the keyword, (b) autocomplete long-tails, (c) 2-3
  broad category tags. Deduplicate, put the exact main keyword first, keep the
  total under ~450 characters.
