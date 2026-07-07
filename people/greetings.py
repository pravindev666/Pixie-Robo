"""
Contextual Greetings Generator.
Generates personalized phrases based on relationship role, confidence %, and time of day.
"""

from typing import Optional

class GreetingsGenerator:
    @staticmethod
    def generate(name: str, relationship_role: str, confidence: float, time_of_day: str = "day", custom_greeting: Optional[str] = None) -> str:
        if custom_greeting:
            return custom_greeting

        if confidence < 0.60:
            return "...Hello there."
        elif confidence < 0.85:
            return "...Welcome back."
        else:
            if relationship_role == "father" or name.lower() == "dad":
                return "...Welcome back, Dad."
            elif relationship_role == "mother" or name.lower() == "mom":
                return "...Welcome back, Mom."
            elif relationship_role == "owner" or relationship_role == "master":
                return f"...Good {time_of_day}, {name}."
            else:
                return f"...Good to see you, {name}."
