"""
Kernel Configuration Manager.
Loads and validates system configurations from config.yaml.
"""

import os
from pathlib import Path
from typing import Any, Dict
import yaml

DEFAULT_CONFIG: Dict[str, Any] = {
    "system": {
        "name": "Pixie-Robo",
        "version": "2.2.0",
        "environment": "development",
        "tick_interval_ms": 100,
    },
    "api": {
        "host": "0.0.0.0",
        "port": 8420,
    },
    "database": {
        "db_path": "database/pixie.db",
    },
    "logging": {
        "log_dir": "logs",
        "level": "INFO",
    },
    "personality": {
        "mood_decay_rate": 0.05,
        "energy_decay_rate": 0.02,
    },
}

class SystemConfig:
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self.raw_config: Dict[str, Any] = DEFAULT_CONFIG.copy()
        self.load()

    def load(self) -> None:
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if isinstance(data, dict):
                        self._merge_dict(self.raw_config, data)
            except Exception as e:
                print(f"[Config] Error loading {self.config_path}: {e}. Using defaults.")

    def _merge_dict(self, target: Dict[str, Any], source: Dict[str, Any]) -> None:
        for k, v in source.items():
            if isinstance(v, dict) and k in target and isinstance(target[k], dict):
                self._merge_dict(target[k], v)
            else:
                target[k] = v

    def get(self, key_path: str, default: Any = None) -> Any:
        keys = key_path.split(".")
        val: Any = self.raw_config
        for k in keys:
            if isinstance(val, dict) and k in val:
                val = val[k]
            else:
                return default
        return val

    @property
    def system_name(self) -> str:
        return str(self.get("system.name", "Pixie-Robo"))

    @property
    def tick_interval_ms(self) -> int:
        return int(self.get("system.tick_interval_ms", 100))

    @property
    def api_port(self) -> int:
        return int(self.get("api.port", 8420))

    @property
    def db_path(self) -> str:
        return str(self.get("database.db_path", "database/pixie.db"))

    @property
    def log_dir(self) -> str:
        return str(self.get("logging.log_dir", "logs"))
