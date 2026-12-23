import argparse
import json
from datetime import date
from pathlib import Path

from .data import load_messages
from .categories import DEFAULT, load_categories
from .evaluate import baseline_test, category_test, false_alarms, family_pairs, time_travel
from .index import build_index
from .match import check
from .normal import import_normal, load_normal
from .verdict import calibrated
from .reddit import import_reddit, read_labels


VERDICT = DEFAULT.parent / "verdict_model.json"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="banyan", description="Scam family trees from dated messages.")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="build the index the website loads")
    build.add_argument("messages", type=Path)
    build.add_argument("out", type=Path)
    build.add_argument("--categories", type=Path, default=DEFAULT)
    build.add_argument("--verdict", type=Path, default=VERDICT, help="verdict model from train-verdict")
    chk = sub.add_parser("check", help="check one message against an index")
    chk.add_argument("index", type=Path)
    chk.add_argument("text")
    ev = sub.add_parser("eval", help="run the time-travel test")
    ev.add_argument("messages", type=Path)
    ev.add_argument("cutoff", type=date.fromisoformat)
    ev.add_argument("--categories", type=Path, default=DEFAULT)
    ev.add_argument("--normal", type=Path, help="normal messages (from import-normal) to count false alarms on")
    imp = sub.add_parser("import-reddit", help="turn the Reddit scam reports into Banyan messages")
    imp.add_argument("raw_dir", type=Path)
    imp.add_argument("out", type=Path)
    imp.add_argument("--labels", type=Path, help="CSV of hand-written family labels (id, family)")
    tv = sub.add_parser("train-verdict", help="train the scam filter on scams and normal messages")
    tv.add_argument("messages", type=Path)
    tv.add_argument("normal", type=Path)
    tv.add_argument("out", type=Path, nargs="?", default=VERDICT)
    norm = sub.add_parser("import-normal", help="turn the normal-message datasets into one file")
    norm.add_argument("raw_dir", type=Path)
    norm.add_argument("out", type=Path)
    args = parser.parse_args(argv)

    if args.command == "build":
        verdict = json.loads(args.verdict.read_text(encoding="utf-8")) if args.verdict.exists() else None
        index = build_index(load_messages(args.messages), load_categories(args.categories), verdict)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"{index['messages']} messages, {len(index['versions'])} versions, "
              f"{len(index['families'])} families -> {args.out}")
    elif args.command == "check":
        index = json.loads(args.index.read_text(encoding="utf-8"))
        print(json.dumps(check(args.text, index), ensure_ascii=False, indent=2))
    elif args.command == "train-verdict":
        model = calibrated([m.text for m in load_messages(args.messages)], load_normal(args.normal))
        args.out.write_text(json.dumps(model, ensure_ascii=False, sort_keys=True, indent=0), encoding="utf-8")
        print(f"{len(model['weights'])} words; likely above {model['likely_above']}, "
              f"very likely above {model['very_likely_above']} -> {args.out}")
    elif args.command == "import-normal":
        counts = import_normal(args.raw_dir, args.out)
        print(", ".join(f"{n} from {source}" for source, n in counts.items()) + f" distinct normal messages -> {args.out}")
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
        if args.normal:
            normal = load_normal(args.normal)
            b = baseline_test(messages, args.cutoff, normal)
            print(f"Against a plain scam filter (naive Bayes, no families), on {b['scams']} scams after the cutoff and "
                  f"{b['normal']} held-out normal messages: family tree flags {b['tree_scams']} scams and "
                  f"{b['tree_normal']} normal; plain filter flags {b['baseline_scams']} scams and {b['baseline_normal']} normal; "
                  f"together they flag {b['both_scams']} scams.")
            verdict = json.loads(VERDICT.read_text(encoding="utf-8")) if VERDICT.exists() else None
            index = build_index(messages, load_categories(args.categories), verdict)
            f = false_alarms(normal, index)
            print(f"False alarms, index built from all messages: of {f['normal']} normal messages, "
                  f"{f['flagged']} called likely a scam, {f['given_category']} given a scam type "
                  f"(the verdict model learned from these messages, so this count is optimistic).")


if __name__ == "__main__":
    main()
