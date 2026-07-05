"""vidIQ-style SEO scorer for a video's title / description / tags.

CLI usage:
  python seo_score.py --title "..." [--description "..."] [--tags "a,b,c"] [--keyword "main keyword"]
  python seo_score.py --video <url_or_id> [--keyword "main keyword"]   # fetch then score

Prints JSON: overall score /100, per-part scores, and concrete fixes.
Heuristics are transparent so Claude can explain every point lost.
"""
import argparse
import json
import re
import sys

from config import get_config


def score_title(title, keyword):
    pts, fixes, max_pts = 0, [], 30
    n = len(title)
    if 20 <= n <= 70:
        pts += 10
    else:
        fixes.append(f"Title is {n} chars; aim for 20-70 (60 is the sweet spot before truncation).")
    if keyword and keyword.lower() in title.lower():
        pts += 10
        if title.lower().startswith(keyword.lower()):
            pts += 3
        else:
            fixes.append("Move the main keyword toward the start of the title.")
    elif keyword:
        fixes.append(f'Main keyword "{keyword}" is missing from the title.')
    if re.search(r"\d", title):
        pts += 3
    else:
        fixes.append("Numbers in titles lift CTR (e.g. '5 tips', '2026').")
    if re.search(r"[A-Z]{4,}", title):
        fixes.append("Avoid long ALL-CAPS words; they can look spammy.")
    else:
        pts += 2
    if any(w in title.lower() for w in ("how", "why", "what", "best", "vs", "guide", "first")):
        pts += 2
    return min(pts, max_pts), max_pts, fixes


def score_description(desc, keyword):
    pts, fixes, max_pts = 0, [], 30
    n = len(desc or "")
    if n >= 250:
        pts += 10
    elif n > 0:
        fixes.append(f"Description is {n} chars; write 250+ (first 150 matter most for search).")
    else:
        fixes.append("Description is empty — this is the biggest easy win.")
    first150 = (desc or "")[:150].lower()
    if keyword and keyword.lower() in first150:
        pts += 10
    elif keyword:
        fixes.append("Put the main keyword in the first 150 characters of the description.")
    if desc and ("http://" in desc or "https://" in desc):
        pts += 3
    if desc and re.search(r"\d{1,2}:\d{2}", desc):
        pts += 4  # timestamps/chapters
    else:
        fixes.append("Add timestamps (chapters) — YouTube surfaces them in search.")
    if desc and "#" in desc:
        pts += 3
    else:
        fixes.append("Add 2-3 relevant #hashtags at the end of the description.")
    return min(pts, max_pts), max_pts, fixes


def score_tags(tags, keyword):
    pts, fixes, max_pts = 0, [], 25
    tags = tags or []
    n = len(tags)
    if 10 <= n <= 35:
        pts += 8
    elif n > 0:
        fixes.append(f"{n} tags found; use 10-35 mixing broad and specific.")
    else:
        fixes.append("No tags at all — add 10-35.")
    if keyword and any(keyword.lower() in t.lower() for t in tags):
        pts += 8
    elif keyword:
        fixes.append("Main keyword should appear in the tags (exact phrase first).")
    total_chars = sum(len(t) for t in tags)
    if 100 <= total_chars <= 500:
        pts += 5
    long_tail = sum(1 for t in tags if len(t.split()) >= 3)
    if long_tail >= 3:
        pts += 4
    else:
        fixes.append("Add long-tail tags (3+ words) — easier to rank for.")
    return min(pts, max_pts), max_pts, fixes


def score_all(title, description, tags, keyword):
    t, tmax, tfix = score_title(title or "", keyword)
    d, dmax, dfix = score_description(description, keyword)
    g, gmax, gfix = score_tags(tags, keyword)
    # 15 bonus points reserved: keyword consistency across all three parts
    bonus = 0
    if keyword:
        hit = sum([
            keyword.lower() in (title or "").lower(),
            keyword.lower() in (description or "").lower(),
            any(keyword.lower() in x.lower() for x in (tags or [])),
        ])
        bonus = hit * 5
    overall = t + d + g + bonus
    return {
        "overall_score": overall,
        "grade": ("A" if overall >= 85 else "B" if overall >= 70 else
                  "C" if overall >= 50 else "D" if overall >= 30 else "F"),
        "keyword": keyword or "(none given — scores are partial)",
        "parts": {
            "title": {"score": t, "max": tmax, "fixes": tfix},
            "description": {"score": d, "max": dmax, "fixes": dfix},
            "tags": {"score": g, "max": gmax, "fixes": gfix},
            "keyword_consistency_bonus": {"score": bonus, "max": 15},
        },
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--title", default=None)
    p.add_argument("--description", default="")
    p.add_argument("--tags", default="", help="comma-separated")
    p.add_argument("--keyword", default=None)
    p.add_argument("--video", default=None, help="video URL/ID: fetch fields then score")
    args = p.parse_args()

    title, desc, tags = args.title, args.description, \
        [t.strip() for t in args.tags.split(",") if t.strip()]

    if args.video:
        import yt_api
        cfg = get_config()
        info = yt_api.cmd_video(cfg, argparse.Namespace(target=args.video))
        if "error" in info:
            raise SystemExit(info["error"])
        title, desc, tags = info["title"], info["description"], info["tags"]

    if not title:
        raise SystemExit("Provide --title or --video")
    json.dump(score_all(title, desc, tags, args.keyword), sys.stdout,
              indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
