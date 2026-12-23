import argparse
import json
from datetime import date
from pathlib import Path

from .data import load_messages
from .categories import DEFAULT, load_categories
from .evaluate import category_test, family_pairs, time_travel
from .index import build_index
from .match import check
from .reddit import import_reddit, read_labels


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="banyan", description="Scam family trees from dated messages.")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="build the index the website loads")
    build.add_argument("messages", type=Path)
    build.add_argument("out", type=Path)
    build.add_argument("--categories", type=Path, default=DEFAULT)
    chk = sub.add_parser("check", help="check one message against an index")
    chk.add_argument("index", type=Path)
    chk.add_argument("text")
    ev = sub.add_parser("eval", help="run the time-travel test")
    ev.add_argument("messages", type=Path)
    ev.add_argument("cutoff", type=date.fromisoformat)
    ev.add_argument("--categories", type=Path, default=DEFAULT)
    imp = sub.add_parser("import-reddit", help="turn the Reddit scam reports into Banyan messages")
    imp.add_argument("raw_dir", type=Path)
    imp.add_argument("out", type=Path)
    imp.add_argument("--labels", type=Path, help="CSV of hand-written family labels (id, family)")
    args = parser.parse_args(argv)

    if args.command == "build":
        index = build_index(load_messages(args.messages), load_categories(args.categories))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{index['messages']} messages, {len(index['versions'])} versions, "
              f"{len(index['families'])} families -> {args.out}")
    elif args.command == "check":
        index = json.loads(args.index.read_text(encoding="utf-8"))
        print(json.dumps(check(args.text, index), ensure_ascii=False, indent=2))
    elif args.command == "import-reddit":
        labels = read_labels(args.labels) if args.labels else {}
        kept, seen, labelled = import_reddit(args.raw_dir, args.out, labels)
        print(f"{seen} reports read, {kept} distinct Indian messages kept, {labelled} with a family label "
              f"-> {args.out}")
        if labels and labelled < len(labels):
            print(f"Warning: {len(labels) - labelled} labels match no message; their ids changed after a cleaning change.")
    else:
        messages = load_messages(args.messages)
        r = time_travel(messages, args.cutoff)
        label = "Example data, not real results" if r["example_data"] else "Real data"
        print(f"Time-travel test ({label}). Cutoff {r['cutoff']}.")
        print(f"All {r['all_messages']} messages after the cutoff, flagged as a scam: "
              f"family tree {r['all_tree_caught']}, blocklist {r['all_blocklist_caught']}.")
        right = (f"put {r['new_tree_right_family']} of {r['new_labelled']} labelled in the right family" if r["labelled"]
                 else "the right family is not measured, because the data has no family labels")
        print(f"{r['new_versions']} new versions: family tree flagged {r['new_tree_caught']}; {right}; "
              f"blocklist flagged {r['new_blocklist_caught']}.")
        if r["labelled"]:
            f = family_pairs(messages)
            print(f"Family test over {f['labelled']} labelled messages: of {f['same_label']} pairs with the same label, "
                  f"the engine joins {f['same_label_joined']}; of {f['joined']} pairs it joins, "
                  f"{f['same_label_joined']} share a label.")
            c = category_test(messages, args.cutoff, load_categories(args.categories))
            print(f"Category test over {c['tested']} labelled messages after the cutoff: the classifier picks the right "
                  f"category for {c['right_category']}, the tree finds the right family for {c['right_family']}; "
                  f"the classifier gets {c['rescued']} right where the tree did not.")


if __name__ == "__main__":
    main()
