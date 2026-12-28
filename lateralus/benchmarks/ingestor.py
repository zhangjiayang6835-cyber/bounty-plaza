import json
import os
from typing import List, Dict, Any
from .models import BenchmarkMetric, BenchmarkSession

class BenchmarkIngestor:
    """Handles the ingestion and storage of benchmark data."""

    def __init__(self, storage_path: str = "benchmarks_history.json"):
        self.storage_path = storage_path

    def parse_json_report(self, raw_json: str, commit_hash: str, env_info: Dict[str, str]) -> BenchmarkSession:
        """
        Parses a JSON string containing benchmark results.
        Expected format: List of objects with {name, value, unit}
        """
        try:
            data = json.loads(raw_json)
            metrics = []
            
            # Handle both single objects and lists
            if isinstance(data, dict):
                items = data.get("benchmarks", [data])
            else:
                items = data

            for item in items:
                metric = BenchmarkMetric(
                    name=str(item.get("name", "unknown")),
                    value=float(item.get("value", 0.0)),
                    unit=str(item.get("unit", "n/a")),
                    variance=float(item.get("variance", 0.0)),
                    iterations=int(item.get("iterations", 1))
                )
                metrics.append(metric)

            return BenchmarkSession(
                commit_hash=commit_hash,
                timestamp=os.path.getmtime(__file__) if not hasattr(os, 'time') else 0.0, # Fallback
                environment=env_info,
                results=metrics
            )
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            raise ValueError(f"Failed to parse benchmark data: {str(e)}")

    def save_session(self, session: BenchmarkSession) -> bool:
        """Appends the session to the historical storage."""
        history = []
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except json.JSONDecodeError:
                history = []

        history.append(session.to_dict())

        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2)
        
        return True

    def get_latest_results(self) -> List[Dict[str, Any]]:
        """Retrieves the most recent benchmark session."""
        if not os.path.exists(self.storage_path):
            return []
        
        with open(self.storage_path, 'r', encoding='utf-8') as f:
            history = json.load(f)
            return history[-1] if history else []
