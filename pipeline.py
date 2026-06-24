import sys
from executor import execute_pipeline

if __name__ == "__main__":
    pipeline_path = sys.argv[1] if len(sys.argv) > 1 else "pipeline.yaml"
    results = execute_pipeline(pipeline_path)
    failed = any(r.status == "failed" for r in results)
    sys.exit(1 if failed else 0)
