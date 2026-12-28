"""Import/export seed populations: metagraph snapshots (JSON) and CSV traces.

A snapshot is the JSON written by ``mechfuzz snapshot`` (or
:func:`mechfuzz.bittensor_adapter.fetch_snapshot`). A CSV trace is one
miner per row with the MinerResponse columns, for teams that log their own
validator epochs.
"""
from __future__ import annotations

import csv
import json
from typing import List, Tuple

from .bittensor_adapter import population_from_neurons
from .models import MinerResponse

_CSV_FLOATS = ("quality", "latency_ms", "uptime", "coverage")


def load_snapshot(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        snapshot = json.load(fh)
    if "neurons" not in snapshot:
        raise ValueError(f"{path}: not a mechfuzz metagraph snapshot "
                         "(missing 'neurons')")
    return snapshot


def save_snapshot(snapshot: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(snapshot, fh, indent=1)
        fh.write("\n")


def population_from_snapshot(snapshot: dict,
                             *, earning_only: bool = True
                             ) -> List[MinerResponse]:
    return population_from_neurons(snapshot["neurons"],
                                   earning_only=earning_only)


def load_population_file(path: str) -> Tuple[List[MinerResponse], str]:
    """Load a seed population from a snapshot JSON or a CSV trace."""
    if path.endswith(".csv"):
        return load_csv_population(path), f"csv trace {path}"
    snapshot = load_snapshot(path)
    label = (f"SN{snapshot.get('netuid')} {snapshot.get('name', '')} "
             f"metagraph @ block {snapshot.get('block')} ({path})")
    return population_from_snapshot(snapshot), label


def load_csv_population(path: str) -> List[MinerResponse]:
    population = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            values = {"uid": int(row["uid"]), "owner": row["owner"]}
            for field in _CSV_FLOATS:
                if row.get(field):
                    values[field] = float(row[field])
            if row.get("fingerprint"):
                values["fingerprint"] = row["fingerprint"]
            if row.get("cached"):
                values["cached"] = row["cached"].strip().lower() in (
                    "1", "true", "yes")
            population.append(MinerResponse(**values))
    if not population:
        raise ValueError(f"{path}: no miner rows")
    return population
