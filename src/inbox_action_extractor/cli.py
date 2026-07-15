"""Command-line entry point.

Usage:
    inbox-action-extractor INPUT [--out-md FILE] [--out-csv FILE] [--provider anthropic|openai]

INPUT is a path to a .txt or .eml file, or "-" to read raw text from stdin.
"""

import argparse
import sys
from typing import List, Optional

from . import llm, parser as thread_parser
from .formatter import to_markdown, write_outputs


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="inbox-action-extractor",
        description="Extract a structured action-item list from raw email/thread text.",
    )
    ap.add_argument(
        "input",
        help="Path to a .txt or .eml file, or '-' to read from stdin.",
    )
    ap.add_argument("--out-md", default="action-items.md", help="Markdown output path (default: action-items.md)")
    ap.add_argument("--out-csv", default="action-items.csv", help="CSV output path (default: action-items.csv)")
    ap.add_argument("--provider", choices=["anthropic", "openai"], default=None, help="Override LLM provider")
    ap.add_argument("--stdout", action="store_true", help="Also print the Markdown table to stdout")
    return ap


def read_input(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    return thread_parser.load_text(source)


def run(argv: Optional[List[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)

    thread_text = read_input(args.input)
    if not thread_text.strip():
        print("error: no input text found", file=sys.stderr)
        return 1

    try:
        items = llm.extract_action_items(thread_text, provider=args.provider)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"error: could not parse model response: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # provider SDK errors (auth, network, rate limit, etc.)
        print(f"error: LLM call failed: {exc}", file=sys.stderr)
        return 1

    write_outputs(items, args.out_md, args.out_csv)
    print(f"Wrote {len(items)} action item(s) to {args.out_md} and {args.out_csv}")
    if args.stdout:
        print()
        print(to_markdown(items))
    return 0


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()
