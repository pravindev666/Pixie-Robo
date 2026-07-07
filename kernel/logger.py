"""
Multi-file system logger.
Directs system logs to specialized log files under logs/:
- behavior.log
- events.log
- vision.log
- memory.log
- voice.log
- errors.log
"""

import logging
from pathlib import Path
from typing import Dict, Optional

class SystemLogger:
    def __init__(self, log_dir: str = "logs", level: str = "INFO"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.level = getattr(logging, level.upper(), logging.INFO)
        self.loggers: Dict[str, logging.Logger] = {}
        self._setup_loggers()

    def _setup_loggers(self) -> None:
        log_files = {
            "behavior": "behavior.log",
            "events": "events.log",
            "vision": "vision.log",
            "memory": "memory.log",
            "voice": "voice.log",
            "errors": "errors.log",
            "kernel": "kernel.log",
        }

        formatter = logging.Formatter(
            "[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        for name, filename in log_files.items():
            logger = logging.getLogger(f"pixie.{name}")
            logger.setLevel(self.level)
            logger.propagate = False
            
            # File Handler
            filepath = self.log_dir / filename
            fh = logging.FileHandler(filepath, encoding="utf-8")
            fh.setFormatter(formatter)
            logger.addHandler(fh)

            # Console Handler for kernel and errors
            if name in ("kernel", "errors"):
                ch = logging.StreamHandler()
                ch.setFormatter(formatter)
                logger.addHandler(ch)

            self.loggers[name] = logger

    def get_logger(self, name: str = "kernel") -> logging.Logger:
        return self.loggers.get(name, self.loggers["kernel"])

# Global Logger Singleton
_logger_instance: Optional["SystemLogger"] = None

def init_logging(log_dir: str = "logs", level: str = "INFO") -> SystemLogger:
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = SystemLogger(log_dir, level)
    return _logger_instance

def get_logger(name: str = "kernel") -> logging.Logger:
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = SystemLogger()
    return _logger_instance.get_logger(name)
