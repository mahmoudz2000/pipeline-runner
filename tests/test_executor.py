import os
import sys
import pytest
import yaml

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from executor import load_pipeline, run_stage
from logger_setup import setup_logger


# ── load_pipeline ──────────────────────────────────────────────────────────────

def test_load_pipeline_valid(tmp_path):
    p = tmp_path / "pipeline.yaml"
    p.write_text("name: test\nstages:\n  - name: build\n    command: echo hi\n")
    data = load_pipeline(str(p))
    assert data["name"] == "test"
    assert len(data["stages"]) == 1


def test_load_pipeline_missing_stages(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("name: oops\n")
    with pytest.raises(ValueError, match="stages"):
        load_pipeline(str(p))


def test_load_pipeline_stage_missing_command(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("name: x\nstages:\n  - name: build\n")
    with pytest.raises(ValueError, match="command"):
        load_pipeline(str(p))


# ── run_stage ──────────────────────────────────────────────────────────────────

@pytest.fixture
def logger():
    return setup_logger("test")


def test_run_stage_passes(logger):
    stage = {"name": "greet", "command": "echo hello", "retries": 0}
    result = run_stage(stage, logger)
    assert result.status == "passed"
    assert result.retries_used == 0


def test_run_stage_fails_no_retry(logger):
    stage = {"name": "bad", "command": "exit 1", "retries": 0}
    result = run_stage(stage, logger)
    assert result.status == "failed"
    assert result.retries_used == 0


def test_run_stage_retries_then_passes(logger, monkeypatch):
    calls = {"n": 0}
    import subprocess

    original_run = subprocess.run

    def fake_run(cmd, **kwargs):
        calls["n"] += 1
        if calls["n"] < 3:
            return type("R", (), {"returncode": 1, "stdout": "", "stderr": ""})()
        return type("R", (), {"returncode": 0, "stdout": "ok", "stderr": ""})()

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr("time.sleep", lambda _: None)

    stage = {"name": "flaky", "command": "echo test", "retries": 2}
    result = run_stage(stage, logger)
    assert result.status == "passed"
    assert result.retries_used == 2
