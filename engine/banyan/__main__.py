import argparse
import json
from datetime import date
from pathlib import Path

from .data import load_messages
from .evaluate import time_travel
from .index import build_index
from .match import check


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="banyan", description="Scam family trees from dated messages.")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="build the index the website loads")
    build.add_argument("messages", type=Path)
    build.add_argument("out", type=Path)
    chk = sub.add_parser("check", help="check one message against an index")
    chk.add_argument("index", type=Path)
    chk.add_argument("text")
    ev = sub.add_parser("eval", help="run the time-travel test")
    ev.add_argument("messages", type=Path)
    ev.add_argument("cutoff", type=date.fromisoformat)
    args = parser.parse_args(argv)

    if args.command == "build":
        index = build_index(load_messages(args.messages))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{index['messages']} messages, {len(index['versions'])} versions, "
              f"{len(index['families'])} families -> {args.out}")
    elif args.command == "check":
        index = json.loads(args.index.read_text(encoding="utf-8"))
        print(json.dumps(check(args.text, index), ensure_ascii=False, indent=2))
    else:
        r = time_travel(load_messages(args.messages), args.cutoff)
        label = "Example data, not real results" if r["example_data"] else "Real data"
        print(f"Time-travel test ({label}). Cutoff {r['cutoff']}.")
        print(f"All {r['all_messages']} messages after the cutoff, flagged as a scam: "
              f"family tree {r['all_tree_caught']}, blocklist {r['all_blocklist_caught']}.")
        print(f"{r['new_versions']} new versions: family tree flagged {r['new_tree_caught']} and put "
              f"{r['new_tree_right_family']} in the right family; blocklist flagged {r['new_blocklist_caught']}.")


if __name__ == "__main__":
    main()
