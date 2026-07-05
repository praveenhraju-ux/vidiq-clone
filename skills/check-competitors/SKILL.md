---
name: check-competitors
description: Spy on competitor YouTube channels — subscribers, views, upload pace, best recent videos, side-by-side comparisons, and comment analysis. Use whenever the user names a YouTube channel and wants stats, asks "how is X channel doing", "compare my channel with Y", "what's working for Z", wants to know what to learn from another creator, or asks what viewers are saying in comments.
---

# Check Competitors (channel spy)

Scripts live in `../_youtube-toolkit/`. Run from inside that folder; all
output is JSON.

## What you can do

**1. One channel deep-dive:**
```bash
python yt_api.py channel "@handle"
```
Returns subs, total views, video count, and the last 10 uploads with views.
From the recent uploads, work out and report: upload frequency (videos/week),
average views per video, which recent video over- or under-performed vs that
average (that's the interesting part — say WHY it likely popped, based on its
title/topic), and views-per-subscriber as a health signal.

**2. Side-by-side comparison:**
```bash
python yt_api.py compare "@channel1" "@channel2" "@mychannel"
```
Present as a compact table: subs, total views, videos, avg views/upload,
upload pace. Include the user's own channel from config.json (`my_channel`)
when they say "compare with me".

**3. What are viewers saying:**
```bash
python yt_api.py comments "<video url>" --max 50
```
Summarize themes yourself: what people loved, complained about, and requested
(video ideas hide in comment requests — call those out explicitly).

**4. Deeper "what's working" analysis:** pull `channel` for the competitor,
then `video` on their 2-3 best recent uploads to see their tags and
descriptions. Report patterns: title formulas, video length, tag strategy.

## Notes

- Tracked competitors live in `config.json` → `competitors`. When the user says
  "track this channel", add it there (keep the list tidy) and mention that the
  dashboard (build-dashboard skill) will show it after a rebuild.
- Numbers change daily; always mention data is live as of now.
- If the user wants this research stored for later strategy questions, offer
  the deep-research skill (NotebookLM) to file competitor videos into their
  YouTube Research Brain notebook.
