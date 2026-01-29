import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Always resolve relative to project root
log_dir = Path(__file__).resolve().parent.parent / "logs"
log_dir.mkdir(parents=True, exist_ok=True)

log_file = log_dir / "antariksh.log"

# File handler
rotating_handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=5)
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
rotating_handler.setFormatter(formatter)

# Console handler (optional but useful)
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

# Logger setup
logger = logging.getLogger("ANTARIKSH")
logger.setLevel(logging.INFO)
logger.addHandler(rotating_handler)
logger.addHandler(console_handler)
