"""
News & Headline Summarizer Skill.
Provides concise RSS headline summaries without LLM overhead.
"""

from typing import Dict, Any, Optional, List
from events.contracts import Event
from skills.base_skill import BaseSkill

class NewsSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="news", version="1.0.0")
        self.headlines = [
            "Tech innovations highlight new energy efficient robotics.",
            "Local weather forecasts warm sunny afternoons across the region.",
            "Space exploration mission succeeds in lunar orbit insertion."
        ]

    def get_news_summary(self, limit: int = 2) -> str:
        items = " ".join(self.headlines[:limit])
        return f"...Here are today's top headlines: {items}"

    def handle_event(self, event: Event) -> Optional[Dict[str, Any]]:
        if event.event_type == "NewsRequested":
            return {
                "skill": self.name,
                "summary": self.get_news_summary(),
                "action": "speak",
            }
        return None
