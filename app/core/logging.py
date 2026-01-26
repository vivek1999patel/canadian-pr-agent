import logging

from pathlib import Path
from logging.handlers import RotatingFileHandler

def setup_logging():
    root = logging.getLogger()
    if root.handlers:
        return
    
    root.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    # File Handler
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    file_handler = RotatingFileHandler(
        log_dir / "app.log",
        maxBytes=5 * 1024 * 1024,  # 5 MB per file
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    # Suppress httpx logging completely
    logging.getLogger("httpx").setLevel(logging.CRITICAL)
        
    # Optional: Suppress other verbose libraries
    logging.getLogger("sentence_transformers").setLevel(logging.WARNING)
