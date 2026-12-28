from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional, List
import time

@dataclass
class BenchmarkMetric:
    """Represents a single benchmark measurement."""
    name: str
    value: float
    unit: str  # e.g., 'ms', 'ops/s', 'bytes'
    variance: Optional[float] = 0.0
    iterations: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class BenchmarkSession:
    """Represents a collection of benchmarks for a specific commit/version."""
    commit_hash: str
    timestamp: float
    environment: Dict[str, str]
    results: List[BenchmarkMetric]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "commit_hash": self.commit_hash,
            "timestamp": self.timestamp,
            "environment": self.environment,
            "results": [r.to_dict() for r in self.results]
        }
