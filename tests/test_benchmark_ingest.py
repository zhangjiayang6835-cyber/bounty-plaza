import pytest
import json
import os
from lateralus.benchmarks.ingestor import BenchmarkIngestor
from lateralus.benchmarks.models import BenchmarkSession

def test_successful_ingestion(tmp_path):
    storage = tmp_path / "test_bench.json"
    ingestor = BenchmarkIngestor(storage_path=str(storage))
    
    sample_data = json.dumps([
        {"name": "lexer_speed", "value": 120.5, "unit": "ms", "variance": 0.2},
        {"name": "parser_memory", "value": 45.0, "unit": "kb"}
    ])
    
    session = ingestor.parse_json_report(
        sample_data, 
        commit_hash="feat-123", 
        env_info={"os": "linux", "python": "3.10"}
    )
    
    assert len(session.results) == 2
    assert session.results[0].name == "lexer_speed"
    assert session.commit_hash == "feat-123"
    
    ingestor.save_session(session)
    assert os.path.exists(str(storage))
    
    latest = ingestor.get_latest_results()
    assert latest["commit_hash"] == "feat-123"
    assert len(latest["results"]) == 2

def test_invalid_json_handling():
    ingestor = BenchmarkIngestor()
    with pytest.raises(ValueError):
        ingestor.parse_json_report("invalid json", "hash", {})

def test_malformed_data_types():
    ingestor = BenchmarkIngestor()
    malformed = json.dumps([{"name": "test", "value": "not-a-number"}])
    with pytest.raises(ValueError):
        ingestor.parse_json_report(malformed, "hash", {})
