import subprocess
import time
import yaml
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from logger_setup import setup_logger


@dataclass
class StageResult:
    name: str
    status: str          # "passed" | "failed"
    duration: float
    retries_used: int
    stdout: str
    stderr: str


def load_pipeline(path: str) -> dict:
    with open(path, "r") as f:
        data = yaml.safe_load(f)

    if "stages" not in data or not isinstance(data["stages"], list):
        raise ValueError(f"pipeline.yaml must contain a 'stages' list")

    for stage in data["stages"]:
        if "name" not in stage or "command" not in stage:
            raise ValueError(f"Each stage must have 'name' and 'command' fields")

    return data


def run_stage(stage: dict, logger) -> StageResult:
    name = stage["name"]
    command = stage["command"]
    max_retries = stage.get("retries", 0)

    attempt = 0
    start = time.time()

    while True:
        logger.debug(f"[{name.upper()}] running: {command}")
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
        )

        if result.returncode == 0:
            duration = time.time() - start
            return StageResult(
                name=name,
                status="passed",
                duration=duration,
                retries_used=attempt,
                stdout=result.stdout,
                stderr=result.stderr,
            )

        attempt += 1
        if attempt > max_retries:
            duration = time.time() - start
            logger.warning(f"[{name.upper()}] failed after {attempt} attempt(s)")
            return StageResult(
                name=name,
                status="failed",
                duration=duration,
                retries_used=attempt - 1,
                stdout=result.stdout,
                stderr=result.stderr,
            )

        logger.info(f"[{name.upper()}] failed, retrying ({attempt}/{max_retries})...")
        time.sleep(2)


def execute_pipeline(pipeline_path: str = "pipeline.yaml") -> list[StageResult]:
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    logger = setup_logger(run_id)

    pipeline = load_pipeline(pipeline_path)
    pipeline_name = pipeline.get("name", "unnamed-pipeline")
    stages = pipeline["stages"]

    logger.info(f"Starting pipeline: {pipeline_name}")
    results: list[StageResult] = []

    for stage in stages:
        result = run_stage(stage, logger)
        results.append(result)

        retry_note = f", after {result.retries_used} retry" if result.retries_used == 1 else \
                     f", after {result.retries_used} retries" if result.retries_used > 1 else ""
        status_icon = "✓" if result.status == "passed" else "✗"
        print(f"[{result.name.upper():<10}] {status_icon} {result.status} ({result.duration:.1f}s{retry_note})")

        if result.status == "failed":
            logger.error(f"Pipeline halted at stage '{result.name}'")
            break

    passed = sum(1 for r in results if r.status == "passed")
    total = len(stages)
    print(f"\nPipeline completed: {passed}/{total} stages passed")
    logger.info(f"Pipeline finished: {passed}/{total} stages passed")

    return results
