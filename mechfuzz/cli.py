"""CLI: audit a scoring function; snapshot a live subnet metagraph.

    python -m mechfuzz audit --example vulnerable|guarded
    python -m mechfuzz audit --scoring my_validator:score_miners
    python -m mechfuzz snapshot --netuid 64 --out sn64.json   # needs SDK
    python -m mechfuzz audit --example guarded --population-file sn64.json
    python -m mechfuzz audit --example guarded --netuid 64    # live, SDK

Exit code 1 when any invariant fails, so it drops straight into CI as a
pre-launch gate for subnet scoring changes. Chain access is read-only:
no wallet, no transactions.
"""
from __future__ import annotations

import argparse
import importlib
import json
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


def _add_chain_args(parser):
    parser.add_argument("--netuid", type=int,
                        help="live subnet to read via the bittensor SDK")
    parser.add_argument("--network", default="finney",
                        help="SDK network name (default: finney)")
    parser.add_argument("--endpoint",
                        help="explicit wss:// endpoint, overrides --network")


def _live_snapshot(args) -> dict:
    from .bittensor_adapter import fetch_snapshot
    return fetch_snapshot(args.netuid, network=args.network,
                          endpoint=args.endpoint)


def _cmd_snapshot(args) -> int:
    from .bittensor_adapter import analyze_ownership
    from .traces import save_snapshot
    snapshot = _live_snapshot(args)
    if args.out:
        save_snapshot(snapshot, args.out)
    summary = {
        "netuid": snapshot["netuid"], "name": snapshot["name"],
        "block": snapshot["block"], "captured_at": snapshot["captured_at"],
        "ownership": analyze_ownership(snapshot["neurons"]),
    }
    print(json.dumps(summary, indent=2))
    if args.out:
        print(f"wrote {args.out} ({len(snapshot['neurons'])} neurons)")
    return 0


def _cmd_audit(args, parser) -> int:
    if bool(args.example) == bool(args.scoring):
        parser.error("give exactly one of --example or --scoring")
    if args.population_file and args.netuid is not None:
        parser.error("give at most one of --population-file or --netuid")
    scoring = EXAMPLES[args.example] if args.example else \
        _load_scoring(args.scoring)
    target = args.example or args.scoring

    population, label = None, "synthetic honest population"
    if args.population_file:
        from .traces import load_population_file
        population, label = load_population_file(args.population_file)
    elif args.netuid is not None:
        from .traces import population_from_snapshot
        snapshot = _live_snapshot(args)
        population = population_from_snapshot(snapshot)
        label = (f"SN{snapshot['netuid']} {snapshot['name']} live "
                 f"metagraph @ block {snapshot['block']}")

    result = audit(scoring, target=target, seed=args.seed,
                   population=population, population_label=label)
    rendered = RENDERERS[args.format](result)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(rendered + "\n")
        print(f"wrote {args.out}: {result.verdict()}")
    else:
        print(rendered)
    return 0 if (result.passed or args.no_fail) else 1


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
    p.add_argument("--population-file", metavar="FILE",
                   help="seed population: metagraph snapshot JSON or CSV "
                        "trace (see `mechfuzz snapshot`)")
    _add_chain_args(p)

    s = sub.add_parser("snapshot",
                       help="read a live subnet metagraph via the SDK "
                            "(read-only) and save it as JSON")
    _add_chain_args(s)
    s.add_argument("--out", help="write the snapshot JSON to this file")

    args = parser.parse_args(argv)
    try:
        if args.command == "snapshot":
            if args.netuid is None:
                parser.error("snapshot requires --netuid")
            return _cmd_snapshot(args)
        return _cmd_audit(args, parser)
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"mechfuzz: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
