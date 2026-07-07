import unittest
import time
import os
from pathlib import Path
from kernel.config import SystemConfig
from kernel.logger import init_logging, get_logger
from kernel.lifecycle import LifecycleManager

class TestKernel(unittest.TestCase):
    def setUp(self):
        self.config = SystemConfig("config.yaml")

    def test_config_defaults(self):
        self.assertEqual(self.config.system_name, "Pixie-Robo")
        self.assertEqual(self.config.api_port, 8420)
        self.assertEqual(self.config.tick_interval_ms, 100)

    def test_logger_creation(self):
        log_dir = "logs"
        init_logging(log_dir)
        logger = get_logger("kernel")
        logger.info("Test log entry")
        
        kernel_log = Path(log_dir) / "kernel.log"
        self.assertTrue(kernel_log.exists())

    def test_lifecycle_boot_and_shutdown(self):
        lifecycle = LifecycleManager("config.yaml")
        ticks = []
        lifecycle.register_tick_callback(lambda: ticks.append(time.time()))
        
        lifecycle.boot()
        self.assertTrue(lifecycle.is_running)
        time.sleep(0.35)
        lifecycle.shutdown()
        
        self.assertFalse(lifecycle.is_running)
        self.assertGreater(len(ticks), 1)

if __name__ == "__main__":
    unittest.main()
