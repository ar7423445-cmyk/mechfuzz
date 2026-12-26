"""CLI: `python -m mechfuzz audit --example vulnerable|guarded`.

Exit code 1 when any invariant fails, so it drops straight into CI as a
pre-launch gate for subnet scoring changes.
"""
from __future__ import annotations

import argparse
import importlib
import sys

from . import report as report_mod
from .examples import EXAMPLES
from .runner import audit

RENDERERS = {"text": report_mod.to_text, "md": report_mod.to_markdown,
             "json": report_mod.to_json, "html": report_mod.to_html}


def _load_scoring(spec: str):
    """Load `module:function` so teams audit their real validator code."""
    module_name, _, func_name = spec.partition(":")
    module = importlib.import_module(module_name)
    return getattr(module, func_name)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="mechfuzz")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("audit", help="audit a scoring function")
    p.add_argument("--example", choices=sorted(EXAMPLES),
                   help="built-in reference scoring function")
    p.add_argument("--scoring", metavar="MODULE:FUNCTION",
                   help="your scoring function, e.g. validator:score_miners")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--format", choices=sorted(RENDERERS), default="text")
    p.add_argument("--out", help="write report to this file instead of stdout")
    p.add_argument("--no-fail", action="store_true",
                   help="exit 0 even when invariants fail (report-only mode)")
    args = parser.parse_args(argv)

    if bool(args.example) == bool(args.scoring):
        parser.error("give exactly one of --example or --scoring")
    scoring = EXAMPLES[args.example] if args.example else _load_scoring(args.scoring)
    target = args.example or args.scoring

    result = audit(scoring, target=target, seed=args.seed)
    rendered = RENDERERS[args.format](result)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(rendered + "\n")
        print(f"wrote {args.out}: {result.verdict()}")
    else:
        print(rendered)
    return 0 if (result.passed or args.no_fail) else 1


if __name__ == "__main__":
    sys.exit(main())
