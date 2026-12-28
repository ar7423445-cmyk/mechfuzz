"""MechFuzz — property-based adversarial testing for Bittensor scoring.

Core auditing is zero-dependency. Live subnet integration (read-only
metagraph snapshots via the official bittensor SDK) lives in
``mechfuzz.bittensor_adapter`` behind the ``mechfuzz[bittensor]`` extra.
"""
from .models import MinerResponse, ScoringFn
from .runner import AuditReport, audit

__all__ = ["MinerResponse", "ScoringFn", "AuditReport", "audit"]
__version__ = "0.2.0"
