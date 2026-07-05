---
name: video-ideas
description: Generate YouTube video/stream ideas, titles, descriptions, hooks, and thumbnails concepts backed by real data — trending videos, keyword gaps, and competitor performance. Use whenever the user asks "what should I make a video on", wants title options, a description written, help planning content or a stream, asks what's trending in their niche, or wants a content calendar.
---

# Video Ideas (data-backed brainstorming)

Scripts live in `../_youtube-toolkit/`. Run from inside that folder.

The rule that makes this better than plain brainstorming: **gather data first,
create second.** Never invent ideas from nothing when two API calls can show
what's actually working right now.

## Workflow

**1. See what's hot in the niche:**
```bash
python yt_api.py trending --category 20        # 20 = gaming; omit for all
python yt_api.py search "<niche topic>" --order viewCount --max 10
python yt_api.py search "<niche topic>" --order date --max 10   # what's fresh
```

**2. Find the gap.** Compare high-view results vs fresh results: topics with
big views but old/weak recent coverage are open opportunities. Autocomplete
long-tails (`python yt_api.py suggest "..."`) show what people search but
few make videos about.

**3. Create.** For each idea give: a working title (2-3 options), the hook
(first 15 seconds), why the data says it will work, and difficulty to produce.
Draft descriptions with the keyword in the first 150 chars, timestamps
placeholder, and 2-3 hashtags. Run drafts through the scorer before showing:
```bash
python seo_score.py --title "..." --description "..." --tags "..." --keyword "..."
```
Only present titles that score well — fix them first, silently.

**4. For deep topic research** (e.g. planning streams on a new game), hand off
to the deep-research skill: it builds a NotebookLM notebook for the topic and
answers strategy questions from real sources. Offer this when the topic is new
or lore/detail-heavy.

## Notes

- Thumbnail concepts: describe composition, text (3 words max), emotion —
  grounded in what the trending thumbnails in that niche do.
- If the user asks for a content calendar, batch: 1 search + 1 trending call
  covers a week of ideas; don't burn quota on one call per idea.
