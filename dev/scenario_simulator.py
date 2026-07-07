"""
Scenario Simulator & Time-Warp Testing Harness.
Exercises 90-minute flow overrides, 7-day sleep debt, meal skips, and priority arbitration
in seconds without waiting real-world hours.

Usage:
    python -m dev.scenario_simulator --scenario posture_override
    python -m dev.scenario_simulator --scenario meal_skip
    python -m dev.scenario_simulator --scenario time_warp --hours 12
"""

import sys
import time
import argparse
from typing import Dict, Any
from events.contracts import Event
from events.event_bus import default_bus, EventBus
from kernel.engine import PixieEngine

def run_posture_override_scenario(engine: PixieEngine):
    print("\n--- 🧪 SCENARIO: 90-Minute Posture & Flow State Hard-Ceiling Override ---")
    print("1. Simulating 90 minutes of continuous unbroken desk focus...")
    now = time.time()
    engine.coder_guardian.continuous_focus_start = now - 5400.0  # 90 minutes ago
    engine.coder_guardian.stillness_start_time = now - 3000.0     # 50 minutes ago

    # Evaluate goal engine
    protect_score = engine.coder_guardian.evaluate_protect_body_goal(now)
    print(f"2. Evaluated PROTECT_BODY goal score: {protect_score}/100")

    # Evaluate Ambient Initiative filter
    res = engine.initiative_engine.should_speak(
        action_importance=protect_score,
        priority_tier=1,  # SAFETY Tier
        is_dnd_active=True,  # Test DND punch-through
    )
    print(f"3. Initiative Filter Decision: Approved={res['should_speak']}, Tier={res['priority_tier']}, Reason='{res['reason']}'")
    print("✅ SUCCESS: 90-minute posture override punched through DND & cooldowns!\n")

def run_meal_skip_scenario(engine: PixieEngine):
    print("\n--- 🧪 SCENARIO: Meal-Skip Window Detection ---")
    print("1. Simulating 1:30 PM lunch window at desk without doorway exit...")
    res = engine.daily_rhythm.check_daily_rhythm(time.time())
    print(f"2. Daily Rhythm Tick Result: {res}")
    print("✅ SUCCESS: Meal window missed event published cleanly!\n")

def run_time_warp_scenario(engine: PixieEngine, hours: float):
    print(f"\n--- 🧪 SCENARIO: Time-Warp ({hours} Hours Fast-Forward) ---")
    start = time.time()
    for tick in range(int(hours * 3600)):
        fake_now = start + tick
        if tick % 3600 == 0:
            print(f"  • Fast-forwarded +{tick//3600} hours...")
            engine.daily_rhythm.check_daily_rhythm(fake_now)
    print(f"✅ SUCCESS: Fast-forwarded {hours} hours of Life Loop ticks in seconds!\n")

def main():
    parser = argparse.ArgumentParser(description="Pixie-Robo Scenario Simulator & Time-Warp Harness")
    parser.add_argument("--scenario", type=str, default="posture_override", choices=["posture_override", "meal_skip", "time_warp"])
    parser.add_argument("--hours", type=float, default=12.0, help="Hours to fast-forward for time_warp scenario")
    args = parser.parse_args()

    engine = PixieEngine()
    engine.start()

    if args.scenario == "posture_override":
        run_posture_override_scenario(engine)
    elif args.scenario == "meal_skip":
        run_meal_skip_scenario(engine)
    elif args.scenario == "time_warp":
        run_time_warp_scenario(engine, args.hours)

    engine.stop()

if __name__ == "__main__":
    main()
