"""Audit a scoring function against a REAL subnet's metagraph.

Two ways to run this:

1. Offline, from the committed SN64 (Chutes) snapshot captured from
   mainnet (block 9811949, bittensor SDK 11.3.17, read-only):

       python examples/real_subnet.py

2. Live, against any subnet (requires ``pip install 'mechfuzz[bittensor]'``;
   read-only, no wallet, no transactions):

       python examples/real_subnet.py --netuid 64
       python examples/real_subnet.py --netuid 19 --endpoint wss://...

The seed population is the subnet's earning neurons (incentive > 0):
owner = coldkey (real on-chain identity, so the sybil check attacks the
subnet's actual ownership shape), quality = incentive relative to the
top earner. Latency/coverage/output-duplication are not observable from
a metagraph and use neutral defaults — see mechfuzz/bittensor_adapter.py.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mechfuzz import audit
from mechfuzz.bittensor_adapter import analyze_ownership
from mechfuzz.examples import guarded_scoring, vulnerable_scoring
from mechfuzz.report import to_text
from mechfuzz.traces import load_snapshot, population_from_snapshot

SNAPSHOT = os.path.join(os.path.dirname(__file__),
                        "data", "sn64_snapshot.json")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--netuid", type=int,
                        help="fetch this subnet live via the SDK "
                             "(default: committed SN64 snapshot)")
    parser.add_argument("--network", default="finney")
    parser.add_argument("--endpoint", help="explicit wss:// endpoint")
    args = parser.parse_args()

    if args.netuid is not None:
        from mechfuzz.bittensor_adapter import fetch_snapshot
        snapshot = fetch_snapshot(args.netuid, network=args.network,
                                  endpoint=args.endpoint)
    else:
        snapshot = load_snapshot(SNAPSHOT)

    ownership = analyze_ownership(snapshot["neurons"])
    print(f"SN{snapshot['netuid']} {snapshot['name']} @ block "
          f"{snapshot['block']} ({snapshot['captured_at']})")
    print(f"  {ownership['neurons']} neurons, "
          f"{ownership['unique_coldkeys']} unique coldkeys, "
          f"{ownership['multi_uid_coldkeys']} coldkeys hold >1 UID "
          f"({ownership['uids_under_multi_uid_owners']} UIDs, max "
          f"{ownership['max_uids_one_coldkey']} under one coldkey)")
    print(f"  earning neurons: {ownership['earning_neurons']}, "
          f"top neuron incentive {ownership['max_neuron_incentive']:.1%}, "
          f"multi-UID owners capture "
          f"{ownership['multi_uid_incentive_share']:.1%} of incentive\n")

    population = population_from_snapshot(snapshot)
    label = (f"SN{snapshot['netuid']} {snapshot['name']} metagraph "
             f"@ block {snapshot['block']}")
    for name, scoring in (("vulnerable", vulnerable_scoring),
                          ("guarded", guarded_scoring)):
        print(to_text(audit(scoring, target=name, population=population,
                            population_label=label)))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
