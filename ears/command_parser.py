"""
Intent Router & Command Parser.
Maps recognized text phrases to target domain events and skill commands.
Supports person registration, memory storage/recall, device control, and skill triggers.
"""

import re
from typing import Dict, Any, Optional

class CommandParser:
    @staticmethod
    def parse_intent(text: str) -> Dict[str, Any]:
        """
        Parse a cleaned command text (wake word already stripped) into an intent.
        Returns a dict with: intent, event_type, and optional payload.
        """
        t = text.lower().strip()

        # --- Person Registration: "this is my friend ravi" ---
        friend_match = re.search(r"(?:this is my (?:friend|brother|sister|dad|mom|mother|father|colleague|boss)|(?:my name is)|(?:i am)|(?:call me))\s+(\w+)", t)
        if friend_match:
            name = friend_match.group(1).capitalize()
            # Determine relationship from the phrase
            relationship = "friend"
            if "dad" in t or "father" in t:
                relationship = "father"
            elif "mom" in t or "mother" in t:
                relationship = "mother"
            elif "brother" in t:
                relationship = "brother"
            elif "sister" in t:
                relationship = "sister"
            elif "colleague" in t or "boss" in t:
                relationship = "colleague"
            elif "my name is" in t or "i am" in t or "call me" in t:
                relationship = "owner"

            return {
                "intent": "REGISTER_PERSON",
                "event_type": "RegisterPersonRequested",
                "payload": {"name": name, "relationship": relationship},
            }

        # --- Person Deletion / Privacy Compliance: "forget Ravi" / "delete profile Ravi" ---
        forget_match = re.search(r"(?:forget|delete|remove)\s+(?:face\s+|person\s+|profile\s+|)(?:for\s+|)(\w+)", t)
        if forget_match and forget_match.group(1).lower() not in ("that", "this", "something", "everything", "all"):
            name = forget_match.group(1).capitalize()
            return {
                "intent": "FORGET_PERSON",
                "event_type": "ForgetPersonRequested",
                "payload": {"name": name},
            }

        # --- Memory Storage: "remember that I like coffee" ---
        remember_match = re.search(r"remember (?:that |this |)(.+)", t)
        if remember_match:
            content = remember_match.group(1).strip()
            return {
                "intent": "REMEMBER",
                "event_type": "MemoryStoreRequested",
                "payload": {"content": content},
            }

        # --- Memory Recall: "what do you remember" ---
        if any(phrase in t for phrase in ["what do you remember", "what do you know", "tell me what you know", "recall"]):
            return {"intent": "RECALL", "event_type": "MemoryRecallRequested"}

        # --- Weather ---
        if "weather" in t:
            return {"intent": "WEATHER", "event_type": "WeatherRequested"}

        # --- News ---
        if "news" in t or "headline" in t:
            return {"intent": "NEWS", "event_type": "NewsRequested"}

        # --- Time / Clock ---
        if "time" in t or "clock" in t:
            return {"intent": "TIME", "event_type": "TimeRequested"}

        # --- Music ---
        if "music" in t or "play" in t:
            return {"intent": "MUSIC", "event_type": "MusicControl", "payload": {"command": "play"}}

        # --- Timer ---
        timer_match = re.search(r"(?:set a |)timer (?:for |)(\d+)\s*(minute|second|hour)", t)
        if timer_match or "timer" in t:
            duration = 60.0
            if timer_match:
                val = int(timer_match.group(1))
                unit = timer_match.group(2)
                if "hour" in unit:
                    duration = val * 3600
                elif "minute" in unit:
                    duration = val * 60
                else:
                    duration = val
            return {"intent": "TIMER", "event_type": "TimerRequested", "payload": {"duration": duration}}

        # --- Find Phone ---
        if any(phrase in t for phrase in ["where is my phone", "find my phone", "where are you", "find phone"]):
            return {"intent": "FIND_PHONE", "event_type": "FindPhoneRequested"}

        # --- Household Focus / DND Mode ---
        if any(phrase in t for phrase in ["focus mode on", "enable focus", "do not disturb on", "dnd on", "head down"]):
            return {"intent": "FOCUS_MODE_ON", "event_type": "FocusModeRequested", "payload": {"active": True}}

        if any(phrase in t for phrase in ["focus mode off", "disable focus", "do not disturb off", "dnd off"]):
            return {"intent": "FOCUS_MODE_OFF", "event_type": "FocusModeRequested", "payload": {"active": False}}

        # --- Sleep Mode: "good night" / "go to sleep" ---
        if any(phrase in t for phrase in ["good night", "go to sleep", "sleep now", "shut down"]):
            return {"intent": "SLEEP", "event_type": "SleepRequested"}

        # --- Wake Up: "wake up" / "good morning" ---
        if any(phrase in t for phrase in ["wake up", "good morning", "rise and shine"]):
            return {"intent": "WAKE", "event_type": "WakeRequested"}

        # --- Identity: "who am i" / "what's my name" ---
        if any(phrase in t for phrase in ["who am i", "what's my name", "whats my name", "do you know me"]):
            return {"intent": "IDENTITY", "event_type": "IdentityRequested"}

        # --- Work Timer: "how long have i been working" ---
        if any(phrase in t for phrase in ["how long", "working", "been here"]):
            return {"intent": "WORK_TIMER", "event_type": "WorkTimerRequested"}

        # --- Hello / Greeting ---
        if any(phrase in t for phrase in ["hello", "hi", "hey", "howdy", "what's up"]):
            return {"intent": "GREETING", "event_type": "GreetingRequested"}

        # --- Named Protocols (Jarvis Macros) ---
        if "deep work protocol" in t:
            return {"intent": "PROTOCOL_DEEP_WORK", "event_type": "ProtocolRequested", "payload": {"protocol": "deep_work"}}
            
        if "sentry mode" in t:
            return {"intent": "PROTOCOL_SENTRY", "event_type": "ProtocolRequested", "payload": {"protocol": "sentry"}}

        # --- Who are you ---
        if any(phrase in t for phrase in ["who are you", "what are you", "your name"]):
            return {"intent": "SELF_INTRO", "event_type": "SelfIntroRequested"}

        # --- How are you ---
        if any(phrase in t for phrase in ["how are you", "how do you feel", "are you okay"]):
            return {"intent": "STATUS_CHECK", "event_type": "StatusCheckRequested"}

        # --- Unknown ---
        return {"intent": "UNKNOWN", "event_type": "UnknownCommand", "payload": {"text": t}}
