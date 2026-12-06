import os
os.environ["MEMORY_MODE"] = "baseline"
import ai

def test_empty_rank():
    assert ai.rank("hello", []) == []

def test_status():
    result = ai.status()
    assert result["embedding"] and result["nli"]
