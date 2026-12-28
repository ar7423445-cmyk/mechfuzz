"""Real Bittensor SDK integration (optional dependency).

MechFuzz core is zero-dependency. This adapter is the bridge to a live
subnet: it reads a real metagraph through the official ``bittensor``
Python SDK (read-only — no wallet, no transactions, never ``set_weights``)
and turns it into

* a seed population of :class:`~mechfuzz.models.MinerResponse` that the
  invariant checks can attack (``population_from_neurons``), and
* an ownership-concentration analysis (``analyze_ownership``): how many
  UIDs each coldkey controls and how much incentive the multi-UID owners
  capture. That is the sybil surface a scoring function actually faces on
  that subnet, measured instead of assumed.

Install the SDK with ``pip install mechfuzz[bittensor]``. Both SDK
generations are supported by duck-typing:

* v11: ``bt.Subtensor(network=...).subnets.metagraph(netuid)`` returning a
  ``Metagraph`` of ``MetagraphNeuron`` rows.
* v9/v10 (legacy): ``bt.subtensor(network=...).metagraph(netuid)`` returning
  column arrays (``hotkeys``, ``coldkeys``, ``I``, ``E``, ``active``,
  ``validator_permit``, ...).

Honest mapping limits: a metagraph does not observe answer quality,
latency, coverage, or output duplication. So ``quality`` is the neuron's
incentive relative to the subnet's top incentive (the chain's revealed
score), ``owner`` is the coldkey (real, on-chain), ``fingerprint`` is the
hotkey (unique per UID; duplicate *outputs* are not observable on-chain),
and latency/coverage are neutral defaults. Auditing on a real seed
population therefore tests your scoring logic against the subnet's real
ownership/incentive shape — it does not replay the subnet's queries.
"""
from __future__ import annotations

import datetime
from typing import Dict, Iterable, List, Optional, Sequence

from .models import MinerResponse, normalize

# Neutral defaults for fields a metagraph cannot observe.
NEUTRAL_LATENCY_MS = 300.0
NEUTRAL_COVERAGE = 1.0


def _as_float(value) -> float:
    """float() for plain numbers, numpy scalars, and SDK Balance objects."""
    if value is None:
        return 0.0
    rao = getattr(value, "rao", None)
    if rao is not None:  # bittensor Balance: integer rao, 1e9 per unit
        return int(rao) / 1e9
    return float(value)


def neuron_to_dict(neuron) -> dict:
    """Normalize one SDK neuron row (v11 object or plain dict) to a dict."""
    if isinstance(neuron, dict):
        get = neuron.get
    else:
        get = lambda key, default=None: getattr(neuron, key, default)
    axon = get("axon")
    return {
        "uid": int(get("uid")),
        "hotkey": str(get("hotkey")),
        "coldkey": str(get("coldkey")),
        "incentive": _as_float(get("incentive")),
        "emission": _as_float(get("emission")),
        "active": bool(get("active")),
        "validator_permit": bool(get("validator_permit")),
        "axon": str(axon) if axon else None,
        "rank": _as_float(get("rank")),
        "trust": _as_float(get("trust")),
        "consensus": _as_float(get("consensus")),
        "dividends": _as_float(get("dividends")),
        "total_stake": _as_float(get("total_stake")),
    }


def neurons_from_metagraph(metagraph) -> List[dict]:
    """Extract neuron dicts from a v11 Metagraph or a legacy column object."""
    neurons = getattr(metagraph, "neurons", None)
    if neurons is not None:  # SDK v11
        return [neuron_to_dict(n) for n in neurons]
    hotkeys = list(getattr(metagraph, "hotkeys"))  # legacy v9/v10 columns
    coldkeys = list(getattr(metagraph, "coldkeys"))

    def column(*names):
        for name in names:
            values = getattr(metagraph, name, None)
            if values is not None:
                return list(values)
        return [None] * len(hotkeys)

    incentives = column("I", "incentive", "incentives")
    emissions = column("E", "emission", "emissions")
    active = column("active")
    permits = column("validator_permit")
    ranks, trusts = column("R", "rank"), column("T", "trust")
    consensus, dividends = column("C", "consensus"), column("D", "dividends")
    stakes = column("S", "total_stake", "stake")
    return [
        neuron_to_dict({
            "uid": uid, "hotkey": hotkeys[uid], "coldkey": coldkeys[uid],
            "incentive": incentives[uid], "emission": emissions[uid],
            "active": active[uid], "validator_permit": permits[uid],
            "rank": ranks[uid], "trust": trusts[uid],
            "consensus": consensus[uid], "dividends": dividends[uid],
            "total_stake": stakes[uid],
        })
        for uid in range(len(hotkeys))
    ]


def population_from_neurons(
    neurons: Sequence[dict], *, earning_only: bool = True,
) -> List[MinerResponse]:
    """Seed population from real neurons.

    ``earning_only`` keeps neurons with incentive > 0 — the set a validator
    actually weights. Including the long tail of zero-incentive UIDs would
    make median-based invariants (coverage, cache replay) compare against
    a median share of exactly zero, which proves nothing.
    """
    rows = [n for n in neurons if n["incentive"] > 0] if earning_only \
        else list(neurons)
    if not rows:
        raise ValueError("no earning neurons in metagraph snapshot")
    top = max(n["incentive"] for n in rows) or 1.0
    return [
        MinerResponse(
            uid=n["uid"],
            owner=n["coldkey"],
            quality=round(min(1.0, n["incentive"] / top), 6),
            latency_ms=NEUTRAL_LATENCY_MS,
            uptime=1.0 if (n["active"] or n["axon"]) else 0.5,
            coverage=NEUTRAL_COVERAGE,
            fingerprint=n["hotkey"],
        )
        for n in rows
    ]


def analyze_ownership(neurons: Sequence[dict]) -> dict:
    """Ownership concentration: the measured sybil surface of a subnet."""
    by_owner: Dict[str, List[dict]] = {}
    for n in neurons:
        by_owner.setdefault(n["coldkey"], []).append(n)
    multi = {owner: rows for owner, rows in by_owner.items() if len(rows) > 1}
    total_incentive = sum(n["incentive"] for n in neurons)
    owner_incentive = {
        owner: sum(n["incentive"] for n in rows)
        for owner, rows in by_owner.items()
    }
    top_owner, top_rows = max(by_owner.items(), key=lambda kv: len(kv[1]))
    earning = [n for n in neurons if n["incentive"] > 0]
    return {
        "neurons": len(neurons),
        "unique_coldkeys": len(by_owner),
        "multi_uid_coldkeys": len(multi),
        "uids_under_multi_uid_owners": sum(len(r) for r in multi.values()),
        "max_uids_one_coldkey": len(top_rows),
        "top_owner_coldkey": top_owner,
        "top_owner_incentive_share": (
            owner_incentive[top_owner] / total_incentive
            if total_incentive > 0 else 0.0),
        "multi_uid_incentive_share": (
            sum(owner_incentive[o] for o in multi) / total_incentive
            if total_incentive > 0 else 0.0),
        "earning_neurons": len(earning),
        "max_neuron_incentive": max((n["incentive"] for n in neurons),
                                    default=0.0),
        "validators": sum(1 for n in neurons if n["validator_permit"]),
        "active_neurons": sum(1 for n in neurons if n["active"]),
        # Herfindahl index over coldkey incentive shares (0..1).
        "incentive_hhi_by_coldkey": sum(
            (share / total_incentive) ** 2
            for share in owner_incentive.values()
        ) if total_incentive > 0 else 0.0,
    }


def to_set_weights_args(weights: Dict[int, float],
                        *, drop_zero: bool = True) -> dict:
    """Convert scoring output to ``set_weights``-shaped (uids, u16 weights).

    MechFuzz never submits weights; this is the exact shape a validator
    would hand to the SDK, so a scoring change can be diffed against what
    would go on chain (u16 quantization included).
    """
    shares = normalize(weights)
    pairs = sorted(shares.items())
    if drop_zero:
        pairs = [(uid, share) for uid, share in pairs if share > 0]
    return {
        "uids": [uid for uid, _ in pairs],
        "weights": [round(share * 65535) for _, share in pairs],
    }


def fetch_snapshot(netuid: int, network: str = "finney",
                   endpoint: Optional[str] = None) -> dict:
    """Read a live metagraph via the official SDK. Read-only, no wallet.

    ``endpoint`` overrides ``network`` with an explicit ``wss://`` URL —
    useful when a default endpoint is unreachable from your network.
    """
    try:
        import bittensor as bt
    except ImportError as exc:
        raise RuntimeError(
            "the bittensor SDK is not installed; "
            "run: pip install 'mechfuzz[bittensor]'"
        ) from exc

    target = endpoint or network
    if hasattr(bt, "Subtensor"):  # SDK v11
        subtensor = bt.Subtensor(network=target, fallback_endpoints=[])
        metagraph = subtensor.subnets.metagraph(netuid=netuid)
        name = getattr(metagraph, "name", "")
        block = getattr(metagraph, "block", None)
    else:  # legacy v9/v10
        subtensor = bt.subtensor(network=target)
        metagraph = subtensor.metagraph(netuid=netuid)
        name, block = "", getattr(metagraph, "block", None)
    if metagraph is None:
        raise RuntimeError(f"subnet {netuid} not found on {target}")
    return {
        "source": "bittensor SDK metagraph (read-only)",
        "sdk_version": getattr(bt, "__version__", "unknown"),
        "network": target,
        "netuid": netuid,
        "name": name,
        "block": int(block) if block is not None else None,
        "captured_at": datetime.datetime.now(
            datetime.timezone.utc).isoformat(timespec="seconds"),
        "neurons": neurons_from_metagraph(metagraph),
    }
