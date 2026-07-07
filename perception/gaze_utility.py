"""
Shared Gaze & Attention Utility.
Centralizes face orientation, eye contact verification, and camera occlusion checks
off OpenCV Haar cascade output. Used across Coder Guardian, Environment Guardian, and Camera Service.
"""

from typing import Dict, Any, Tuple

class GazeUtility:
    """
    Centralized utility for evaluating eye contact, face distance, and camera occlusion.
    """

    @staticmethod
    def evaluate_gaze(center_x: float, center_y: float, size: float) -> Dict[str, Any]:
        """
        Evaluate if user face is looking directly at camera (eye contact).
        center_x / center_y normalized from -1.0 to 1.0.
        """
        # Eye contact verified if face is near center of frame
        has_eye_contact = abs(center_x) < 0.35 and abs(center_y) < 0.35
        is_occluded = size <= 0.0 or (abs(center_x) > 0.95 and abs(center_y) > 0.95)

        return {
            "has_eye_contact": has_eye_contact,
            "is_occluded": is_occluded,
            "center_x": round(center_x, 2),
            "center_y": round(center_y, 2),
            "size": round(size, 2),
        }
