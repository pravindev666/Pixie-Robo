"""
Skill Manager.
Discovers, registers, enables, disables, and dispatches events to registered skills.
"""

from typing import Dict, List, Any, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus
from skills.base_skill import BaseSkill

class SkillManager:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self._skills: Dict[str, BaseSkill] = {}

    def register_skill(self, skill: BaseSkill) -> None:
        self._skills[skill.name] = skill

    def get_skill(self, name: str) -> Optional[BaseSkill]:
        return self._skills.get(name)

    def list_skills(self) -> List[Dict[str, Any]]:
        return [s.get_manifest() for s in self._skills.values()]

    def dispatch_event(self, event: Event) -> List[Dict[str, Any]]:
        results = []
        for skill in self._skills.values():
            if skill.enabled:
                res = skill.handle_event(event)
                if res:
                    results.append(res)
        return results
