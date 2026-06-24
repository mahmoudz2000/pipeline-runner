import logging
import os
from datetime import datetime

def setup_logger(run_id: str) -> logging.Logger:
    os.makedirs("logs", exist_ok=True)
    log_file = f"logs/pipeline_run_{run_id}.log"

    logger = logging.getLogger("pipelinerunner")
    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    fh = logging.FileHandler(log_file)
    fh.setFormatter(fmt)

    ch = logging.StreamHandler()
    ch.setFormatter(fmt)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger
