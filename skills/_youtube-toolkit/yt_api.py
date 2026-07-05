"""YouTube Data API v3 helper — the data engine behind every skill.

CLI usage (always prints JSON to stdout):
  python yt_api.py video <video_url_or_id>            # stats + tags + SEO fields
  python yt_api.py channel <handle_or_id>             # channel stats + recent uploads
  python yt_api.py search "<query>" [--max 10]        # top results for a keyword
  python yt_api.py suggest "<query>"                  # autocomplete keyword ideas
  python yt_api.py trending [--region IN] [--category 20]
  python yt_api.py comments <video_url_or_id> [--max 50]
  python yt_api.py compare <channel1> <channel2> ...  # side-by-side channel stats

Category 20 = Gaming. No API key needed for `suggest` (uses Google's public
autocomplete endpoint).
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request

from config import get_config, require_api_key

API = "https://www.googleapis.com/youtube/v3"


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def _api(cfg, endpoint, **params):
    if cfg.get("dry_run"):
        return {"items": [], "dry_run": True}
    params["key"] = require_api_key(cfg)
    url = f"{API}/{endpoint}?" + urllib.parse.urlencode(params)
    try:
        return _get(url)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        raise SystemExit(f"YouTube API error {e.code}: {body[:500]}")


def video_id_from(s):
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", s)
    return m.group(1) if m else s.strip()


def resolve_channel_id(cfg, handle):
    handle = handle.strip()
    if re.fullmatch(r"UC[\w-]{22}", handle):
        return handle
    q = handle.lstrip("@")
    data = _api(cfg, "search", part="snippet", q=q, type="channel", maxResults=1)
    items = data.get("items", [])
    if not items:
        raise SystemExit(f"Channel not found: {handle}")
    return items[0]["snippet"]["channelId"]


def cmd_video(cfg, args):
    vid = video_id_from(args.target)
    data = _api(cfg, "videos", part="snippet,statistics,contentDetails", id=vid)
    items = data.get("items", [])
    if not items:
        return {"error": f"video not found: {vid}"}
    v = items[0]
    sn, st = v["snippet"], v.get("statistics", {})
    views = int(st.get("viewCount", 0))
    likes = int(st.get("likeCount", 0))
    comments = int(st.get("commentCount", 0))
    return {
        "id": vid,
        "title": sn["title"],
        "channel": sn["channelTitle"],
        "published": sn["publishedAt"],
        "duration": v.get("contentDetails", {}).get("duration"),
        "views": views,
        "likes": likes,
        "comments": comments,
        "engagement_rate_pct": round((likes + comments) / views * 100, 2) if views else 0,
        "tags": sn.get("tags", []),
        "description": sn.get("description", ""),
        "thumbnail": sn.get("thumbnails", {}).get("high", {}).get("url"),
        "category_id": sn.get("categoryId"),
    }


def _channel_summary(cfg, channel_id):
    data = _api(cfg, "channels", part="snippet,statistics,contentDetails", id=channel_id)
    items = data.get("items", [])
    if not items:
        return {"error": f"channel not found: {channel_id}"}
    c = items[0]
    sn, st = c["snippet"], c.get("statistics", {})
    uploads_pl = c.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
    recent = []
    if uploads_pl:
        pl = _api(cfg, "playlistItems", part="snippet", playlistId=uploads_pl, maxResults=10)
        vids = [i["snippet"]["resourceId"]["videoId"] for i in pl.get("items", [])]
        if vids:
            vd = _api(cfg, "videos", part="snippet,statistics", id=",".join(vids))
            for v in vd.get("items", []):
                vs = v.get("statistics", {})
                recent.append({
                    "id": v["id"],
                    "title": v["snippet"]["title"],
                    "published": v["snippet"]["publishedAt"],
                    "views": int(vs.get("viewCount", 0)),
                    "likes": int(vs.get("likeCount", 0)),
                })
    return {
        "id": channel_id,
        "name": sn["title"],
        "subscribers": int(st.get("subscriberCount", 0)),
        "total_views": int(st.get("viewCount", 0)),
        "video_count": int(st.get("videoCount", 0)),
        "created": sn["publishedAt"],
        "recent_videos": recent,
    }


def cmd_channel(cfg, args):
    return _channel_summary(cfg, resolve_channel_id(cfg, args.target))


def cmd_compare(cfg, args):
    return [_channel_summary(cfg, resolve_channel_id(cfg, t)) for t in args.targets]


def cmd_search(cfg, args):
    data = _api(cfg, "search", part="snippet", q=args.target, type="video",
                maxResults=args.max, order=args.order)
    vids = [i["id"]["videoId"] for i in data.get("items", [])]
    out = []
    if vids:
        vd = _api(cfg, "videos", part="snippet,statistics", id=",".join(vids))
        for v in vd.get("items", []):
            st = v.get("statistics", {})
            out.append({
                "id": v["id"],
                "title": v["snippet"]["title"],
                "channel": v["snippet"]["channelTitle"],
                "published": v["snippet"]["publishedAt"],
                "views": int(st.get("viewCount", 0)),
                "tags": v["snippet"].get("tags", [])[:15],
            })
    return {"query": args.target, "results": out}


def cmd_suggest(cfg, args):
    # Google's public autocomplete endpoint; no API key or quota needed.
    if cfg.get("dry_run"):
        return {"query": args.target, "suggestions": ["sample suggestion"], "dry_run": True}
    url = ("https://suggestqueries.google.com/complete/search?client=youtube&ds=yt&q="
           + urllib.parse.quote(args.target))
    raw = urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=15
    ).read().decode("utf-8", "replace")
    m = re.search(r"\((.*)\)$", raw.strip(), re.S)
    suggestions = []
    if m:
        try:
            parsed = json.loads(m.group(1))
            suggestions = [s[0] for s in parsed[1]]
        except (json.JSONDecodeError, IndexError, TypeError):
            pass
    return {"query": args.target, "suggestions": suggestions}


def cmd_trending(cfg, args):
    params = dict(part="snippet,statistics", chart="mostPopular",
                  regionCode=args.region or cfg["region"], maxResults=args.max)
    if args.category:
        params["videoCategoryId"] = args.category
    data = _api(cfg, "videos", **params)
    return [{
        "id": v["id"],
        "title": v["snippet"]["title"],
        "channel": v["snippet"]["channelTitle"],
        "views": int(v.get("statistics", {}).get("viewCount", 0)),
        "tags": v["snippet"].get("tags", [])[:10],
    } for v in data.get("items", [])]


def cmd_comments(cfg, args):
    vid = video_id_from(args.target)
    data = _api(cfg, "commentThreads", part="snippet", videoId=vid,
                maxResults=min(args.max, 100), order="relevance")
    return [{
        "author": i["snippet"]["topLevelComment"]["snippet"]["authorDisplayName"],
        "text": i["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:500],
        "likes": i["snippet"]["topLevelComment"]["snippet"]["likeCount"],
    } for i in data.get("items", [])]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("video"); s.add_argument("target")
    s = sub.add_parser("channel"); s.add_argument("target")
    s = sub.add_parser("compare"); s.add_argument("targets", nargs="+")
    s = sub.add_parser("search"); s.add_argument("target")
    s.add_argument("--max", type=int, default=10)
    s.add_argument("--order", default="relevance",
                   choices=["relevance", "viewCount", "date", "rating"])
    s = sub.add_parser("suggest"); s.add_argument("target")
    s = sub.add_parser("trending")
    s.add_argument("--region", default=None)
    s.add_argument("--category", default=None)
    s.add_argument("--max", type=int, default=15)
    s = sub.add_parser("comments"); s.add_argument("target")
    s.add_argument("--max", type=int, default=50)

    args = p.parse_args()
    cfg = get_config()
    fn = {"video": cmd_video, "channel": cmd_channel, "compare": cmd_compare,
          "search": cmd_search, "suggest": cmd_suggest, "trending": cmd_trending,
          "comments": cmd_comments}[args.cmd]
    json.dump(fn(cfg, args), sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
