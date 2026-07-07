"""
Animation Contracts Generator.
Maps qualitative expressions (curious, happy, sleepy, relaxed, excited, confused) to physical parameters:
- Ear position matrix (angle, tilt, forward tilt)
- Eye & pupil parameters (pupil_dilation, squint, eyelid_height)
- Head tilt & pose
"""

from typing import Dict, Any

EXPRESSION_CONTRACTS: Dict[str, Dict[str, Any]] = {
    "curious": {
        "ear_left_angle": -0.1,
        "ear_right_angle": 0.2,
        "pupil_dilation": 0.75,
        "head_tilt": 0.25, # Head tilt
        "eyebrow_raise": 0.2,
        "squint": 0.0,
    },
    "happy": {
        "ear_left_angle": 0.15,
        "ear_right_angle": 0.15,
        "pupil_dilation": 0.65,
        "head_tilt": 0.05,
        "eyebrow_raise": 0.1,
        "squint": 0.3, # Happy crescent eyes
    },
    "sleepy": {
        "ear_left_angle": -0.35,
        "ear_right_angle": -0.35,
        "pupil_dilation": 0.4,
        "head_tilt": -0.1,
        "eyebrow_raise": -0.2,
        "squint": 0.6, # Half-closed eyes
    },
    "confused": {
        "ear_left_angle": 0.3,
        "ear_right_angle": -0.2,
        "pupil_dilation": 0.6,
        "head_tilt": -0.3,
        "eyebrow_raise": 0.4,
        "squint": 0.1,
    },
    "relaxed": {
        "ear_left_angle": 0.0,
        "ear_right_angle": 0.0,
        "pupil_dilation": 0.5,
        "head_tilt": 0.0,
        "eyebrow_raise": 0.0,
        "squint": 0.0,
    },
    "excited": {
        "ear_left_angle": 0.25,
        "ear_right_angle": 0.25,
        "pupil_dilation": 0.85,
        "head_tilt": 0.1,
        "eyebrow_raise": 0.3,
        "squint": 0.0,
    },
}

def get_expression_contract(expression_name: str) -> Dict[str, Any]:
    return EXPRESSION_CONTRACTS.get(expression_name, EXPRESSION_CONTRACTS["relaxed"]).copy()
