import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler


def setup_logging():
    try:
        root = logging.getLogger()
        if root.handlers:
            return

        root.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )

        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        # RotatingFileHandler class will create up to 5 news logs file when file size grows over 5 MB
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
        # Suppress sentence_transformers verbose logs
        logging.getLogger("sentence_transformers").setLevel(logging.WARNING)
    except (OSError, PermissionError) as e:
        print(f"Logging setup failed {e}. Using console only Logging.")
        console = logging.StreamHandler()
        console.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
        )
        root.addHandler(console)
