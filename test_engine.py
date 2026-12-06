import os
os.environ["MEMORY_MODE"] = "baseline"
import engine

def test_demo_and_query(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "DB", str(tmp_path / "test.db"))
    engine.demo()
    feb = engine.query("Which Python version does Server A use?", "production", "2026-02-01")
    june = engine.query("Which Python version does Server A use?", "production", "2026-06-15")
    assert "3.10" in feb["answer"]
    assert "3.12" in june["answer"]
    assert june["conflicts"]
    test = engine.query("Which Python version does Server A use?", "testing", "2026-06-15")
    assert "3.11" in test["answer"]

def test_parse():
    p = engine.parse("Server A migrated to Python 3.12")
    assert p["entity"] == "Server A" and p["update"]
