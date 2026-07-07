"""
Lens-Health Self-Diagnostic Module.
Calculates Laplacian variance on rolling frame samples to detect dusty or smudged camera lenses.
If variance stays below 100.0 continuously, publishes CameraLensBlurry event and feeds into
Self-Model physical feelings ("My eyes feel blurry today, could you wipe my lens?").
"""

import time
from typing import Dict, Any, Optional

class LensDiagnostic:
    """
    Rolling Laplacian variance blur detector for camera lens health self-diagnostics.
    """

    def __init__(self, variance_threshold: float = 100.0):
        self.variance_threshold = variance_threshold
        self.blurry_sample_count = 0
        self.last_diagnostic_time = 0.0

    def evaluate_frame_blur(self, frame_variance: float) -> Dict[str, Any]:
        """
        Evaluate rolling frame blur.
        Returns diagnostic status and telemetry feeling string.
        """
        is_blurry = frame_variance < self.variance_threshold

        if is_blurry:
            self.blurry_sample_count += 1
        else:
            self.blurry_sample_count = max(0, self.blurry_sample_count - 1)

        # If blurry for 30 consecutive samples, trigger diagnostic alert
        requires_cleaning = self.blurry_sample_count >= 30
        feeling = "My eyes feel blurry today, could you wipe my lens?" if requires_cleaning else "clear-sighted"

        return {
            "is_blurry": is_blurry,
            "requires_cleaning": requires_cleaning,
            "variance": round(frame_variance, 2),
            "feeling": feeling,
        }
