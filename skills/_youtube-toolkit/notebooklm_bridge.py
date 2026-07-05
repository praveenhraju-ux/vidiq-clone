"""Bridge to NotebookLM via notebooklm-py (https://github.com/teng-lin/notebooklm-py).

Notebook model this toolkit uses:
  * "YouTube Research Brain" — one permanent notebook holding evergreen YouTube
    strategy sources (algorithm guides, retention studies, your niche notes).
  * One notebook PER TOPIC — e.g. going live on Elden Ring => notebook
    "Topic - Elden Ring" holding wikis, lore videos, patch notes, top videos.
  Claude asks questions to BOTH and combines the answers.

CLI usage (all output JSON):
  python notebooklm_bridge.py list
  python notebooklm_bridge.py ensure "<notebook name>"          # create if missing, return id
  python notebooklm_bridge.py add "<notebook name>" <url1> <url2> ...
  python notebooklm_bridge.py ask "<notebook name>" "question"
  python notebooklm_bridge.py research "<topic>" --sources <url1> <url2> ... --question "q"
      # one-shot: ensure "Topic - <topic>" notebook, add sources, ask question,
      # ALSO ask the same question to the Brain notebook, return both answers.

One-time setup: pip install "notebooklm-py[browser]" && notebooklm login
"""
import argparse
import asyncio
import json
import sys

from config import get_config

try:
    from notebooklm import NotebookLMClient
    HAVE_NBLM = True
except ImportError:
    HAVE_NBLM = False

MISSING = {
    "error": "notebooklm-py is not installed or not logged in.",
    "fix": 'Run: pip install "notebooklm-py[browser]"  then: notebooklm login',
}


async def _find_notebook(client, name):
    for nb in await client.notebooks.list():
        if nb.name.strip().lower() == name.strip().lower():
            return nb
    return None


async def _ensure(client, name):
    nb = await _find_notebook(client, name)
    if nb is None:
        nb = await client.notebooks.create(name)
        return nb, True
    return nb, False


def _is_youtube(url):
    return "youtube.com" in url or "youtu.be" in url


async def _add_sources(client, nb_id, urls):
    added, failed = [], []
    for u in urls:
        try:
            if _is_youtube(u):
                await client.sources.add_youtube(nb_id, u)
            else:
                await client.sources.add_url(nb_id, u, wait=True)
            added.append(u)
        except Exception as e:  # noqa: BLE001 — report per-source, keep going
            failed.append({"url": u, "error": str(e)[:200]})
    return added, failed


async def run(args, cfg):
    async with NotebookLMClient.from_storage() as client:
        if args.cmd == "list":
            nbs = await client.notebooks.list()
            return [{"id": n.id, "name": n.name} for n in nbs]

        if args.cmd == "ensure":
            nb, created = await _ensure(client, args.name)
            return {"id": nb.id, "name": nb.name, "created_now": created}

        if args.cmd == "add":
            nb, _ = await _ensure(client, args.name)
            added, failed = await _add_sources(client, nb.id, args.urls)
            return {"notebook": nb.name, "added": added, "failed": failed}

        if args.cmd == "ask":
            nb = await _find_notebook(client, args.name)
            if nb is None:
                return {"error": f'Notebook "{args.name}" not found.'}
            result = await client.chat.ask(nb.id, args.question)
            return {"notebook": nb.name, "question": args.question,
                    "answer": result.answer}

        if args.cmd == "research":
            topic_name = f"Topic - {args.topic}"
            nb, created = await _ensure(client, topic_name)
            added, failed = ([], [])
            if args.sources:
                added, failed = await _add_sources(client, nb.id, args.sources)
            out = {"topic_notebook": topic_name, "created_now": created,
                   "sources_added": added, "sources_failed": failed}
            if args.question:
                r = await client.chat.ask(nb.id, args.question)
                out["topic_answer"] = r.answer
                brain = await _find_notebook(client, cfg["brain_notebook"])
                if brain is not None:
                    br = await client.chat.ask(
                        brain.id,
                        f"For a YouTube video/stream about '{args.topic}': {args.question}",
                    )
                    out["brain_answer"] = br.answer
                else:
                    out["brain_answer"] = (
                        f'(Brain notebook "{cfg["brain_notebook"]}" not found — '
                        "create it and add your evergreen YouTube strategy sources.)"
                    )
            return out
    return {"error": "unknown command"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    s = sub.add_parser("ensure"); s.add_argument("name")
    s = sub.add_parser("add"); s.add_argument("name"); s.add_argument("urls", nargs="+")
    s = sub.add_parser("ask"); s.add_argument("name"); s.add_argument("question")
    s = sub.add_parser("research"); s.add_argument("topic")
    s.add_argument("--sources", nargs="*", default=[])
    s.add_argument("--question", default=None)
    args = p.parse_args()

    cfg = get_config()
    if not HAVE_NBLM:
        json.dump(MISSING, sys.stdout, indent=2); print(); sys.exit(1)
    try:
        result = asyncio.run(run(args, cfg))
    except Exception as e:  # noqa: BLE001 — surface auth/session errors cleanly
        result = {"error": str(e)[:400],
                  "hint": "If this looks like an auth error, run: notebooklm login"}
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
