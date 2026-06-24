# PipelineRunner

A Python CLI tool that reads a YAML pipeline definition and executes build/test/deploy stages — like a simplified Jenkins engine.

## Features (Steps 1–3 complete)
- YAML-defined pipeline stages with `name`, `command`, and `retries`
- Automatic retry with delay on stage failure
- Structured logging to `logs/pipeline_run_<timestamp>.log`
- Live CLI output with pass/fail status per stage

## Usage

```bash
pip install -r requirements.txt
python pipeline.py              # runs pipeline.yaml
python pipeline.py my_pipe.yaml # custom file
```

### Example output
```
[BUILD     ] ✓ passed (0.1s)
[TEST      ] ✗ failed, retrying (1/2)...
[TEST      ] ✓ passed (4.3s, after 1 retry)
[DEPLOY    ] ✓ passed (0.1s)

Pipeline completed: 3/3 stages passed
```

## Pipeline schema

```yaml
name: sample-pipeline
stages:
  - name: build
    command: "echo Building project..."
    retries: 1
  - name: test
    command: "pytest tests/"
    retries: 2
  - name: deploy
    command: "echo Deploying to staging..."
    retries: 0
```

## Run tests

```bash
pytest tests/
```

## Roadmap
- [ ] Step 4: Rich live CLI output
- [ ] Step 5: HTML report generation
- [ ] Step 6: Full test suite
- [ ] Step 7: GitHub Actions CI
