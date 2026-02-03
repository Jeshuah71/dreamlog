import argparse
from .storage import add_entry, load_entries
from .analyze import analyze_entries, write_outputs

def main():
    parser = argparse.ArgumentParser(prog="dreamlog", description="Dream Log Compiler (strange edition).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="Add a dream entry")
    p_add.add_argument("--text", help="Dream text (if omitted, you will be prompted)")

    p_an = sub.add_parser("analyze", help="Analyze all entries")
    p_an.add_argument("--top", type=int, default=10, help="Top motifs to show")

    args = parser.parse_args()

    if args.cmd == "add":
        text = args.text
        if not text:
            print("Paste your dream (end with Ctrl+D / Ctrl+Z):")
            text = ""
            try:
                while True:
                    text += input() + "\n"
            except EOFError:
                text = text.strip()

        entry_id = add_entry(text)
        print(f"Saved entry: {entry_id}")

    elif args.cmd == "analyze":
        entries = load_entries()
        result = analyze_entries(entries, top_n=args.top)
        write_outputs(result)
        print("Wrote output/report.md, output/motifs.json, output/motif_graph.dot")
