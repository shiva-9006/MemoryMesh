import os
os.environ["MEMORY_MODE"] = "baseline"
import ai

def test_lightweight_status():
    s = ai.status()
    assert s["mode"] == "baseline"
    assert s["embedding"] is None
    assert s["loaded"] is False
    assert "no pretrained" in ai.warmup()["message"]
