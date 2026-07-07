"""
Main Entry Engine Orchestrator for Pixie-Robo OS.
Coordinates lifecycle, event logger attachment, continuous Life Loop, and scenario execution across:
Eyes -> Ears -> Brain -> Behavior -> Expression -> Memory -> WebSockets Body Client.

This is Pixie's brain. Every subsystem ticks here. Every decision happens here.
Designed for dedicated LT777 deployment — offline, always-on, always aware.
"""

import signal
import sys
import time
from datetime import datetime
from typing import Dict, Any, Optional, List

from database.db import DatabaseManager
from database.schema import init_db
from database.db_writer import DBWriter
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus
from events.event_logger import EventLogger
from expression.expression_engine import ExpressionEngine
from kernel.lifecycle import LifecycleManager
from learning.learning_engine import LearningEngine
from memory.episodic.episodic_memory import EpisodicMemory
from memory.working.working_memory import WorkingMemory
from perception.face_tracker import FaceTracker
from perception.vision import VisionPerception
from people.relationship_manager import RelationshipSubsystem
from social.attention import AttentionEngine
from social.presence import PresenceMeter
from behavior.state_machine import BehaviorStateMachine
from personality.personality_engine import PersonalityEngine
from scheduler.routine_scheduler import RoutineScheduler
from skills.skill_manager import SkillManager
from skills.weather.weather_skill import WeatherSkill
from skills.clock.clock_skill import ClockSkill
from skills.news.news_skill import NewsSkill
from context.world_model import WorldModel
from behavior.goal_engine import GoalEngine
from memory.consolidation import MemoryConsolidator, DreamEngine
from context.self_model import SelfModel
from behavior.initiative import InitiativeEngine
from services.briefing_service import BriefingService
from behavior.coder_guardian import CoderGuardian
from services.daily_rhythm import DailyRhythmEngine
from services.environment_guardian import EnvironmentGuardian
from services.predictive_engine import PredictiveEngine
from context.digital_twin import RoomDigitalTwin
from social.relationship_graph import RelationshipGraph
from behavior.world_simulator import TinyWorldSimulator
from memory.biological_time import BiologicalTimeEngine
from system.kernel_supervisor import KernelSupervisor
from system.storage_manager import StorageManager
from system.weekly_digest_engine import WeeklyDigestEngine
from system.developer_console import DeveloperConsole
from behavior.protocols import ProtocolRouter
from system.os_state_machine import OSStateMachine, OSState
from system.metrics_engine import MetricsEngine
from context.object_search import ObjectSearchEngine
from behavior.silence_philosophy import SilencePhilosophyEngine
from behavior.reunion_awareness import ReunionAwarenessEngine, FarewellAwarenessEngine
from expression.micro_expression_engine import MicroExpressionEngine
from perception.sound_memory import SoundMemoryEngine, VoiceFamiliarityEngine
from system.hardware_control import HardwareControl
from behavior.intruder_sentinel import IntruderSentinel
from behavior.find_my_helper import FindMyHelper

# Optional hardware services — gracefully degrade if deps missing
try:
    from perception.camera_service import CameraService
    CAMERA_AVAILABLE = True
except ImportError:
    CAMERA_AVAILABLE = False

try:
    from ears.voice_service import VoiceService
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False


class PixieEngine:
    def __init__(self, config_path: str = "config.yaml", db_path: str = "database/pixie.db"):
        self.bus = default_bus
        self.lifecycle = LifecycleManager(config_path)
        self.event_logger = EventLogger(self.bus)

        # Core Persistence & Repositories
        self.db = DatabaseManager(db_path)
        init_db(self.db)
        self.db_writer = DBWriter(db_path)

        # Perception Systems (Eyes & Ears)
        self.vision = VisionPerception(self.bus)
        self.face_tracker = FaceTracker(self.bus)

        # Hardware Camera Service (OpenCV, face detection, brightness)
        self.camera_service: Optional[Any] = None
        if CAMERA_AVAILABLE:
            self.camera_service = CameraService(self.bus)

        # Hardware Voice Service (Vosk offline STT)
        self.voice_service: Optional[Any] = None
        if VOICE_AVAILABLE:
            self.voice_service = VoiceService(self.bus)
            self.voice_service.engine = self

        # Cognition & Social Identity
        self.people_manager = RelationshipSubsystem(self.db)
        self.learning_engine = LearningEngine(self.db, self.bus)
        self.presence_meter = PresenceMeter(self.bus)
        self.attention_engine = AttentionEngine(self.bus)

        # Behavior & Personality
        self.personality = PersonalityEngine(self.bus)
        self.behavior = BehaviorStateMachine(self.bus)
        self.protocol_router = ProtocolRouter(self, self.bus)

        # Expression & Output
        self.expression = ExpressionEngine(self.bus)

        # Cognitive Memory
        self.working_memory = WorkingMemory(time_window_sec=300.0)
        self.episodic_memory = EpisodicMemory(self.db)

        # Scheduler & Companion Care
        self.scheduler = RoutineScheduler(self.bus)

        # Skills Ecosystem
        self.skill_manager = SkillManager(self.bus)
        self._register_default_skills()

        # Shared World Model, Goal Engine, Memory Consolidation & Dream Engine
        self.world_model = WorldModel(self.bus)
        self.goal_engine = GoalEngine(self.bus)
        self.memory_consolidator = MemoryConsolidator(self.db, self.bus)
        self.dream_engine = DreamEngine(self.bus)

        # Self-Model, Ambient Initiative Filter & Daily Briefing Service
        self.self_model = SelfModel(boot_timestamp=time.time(), bus=self.bus)
        self.initiative_engine = InitiativeEngine(self.bus)
        self.briefing_service = BriefingService(self.db, self.bus)
        self.coder_guardian = CoderGuardian(self.bus)

        # Daily Rhythm & Environment Guardian Services
        # Companion State Tracking & Boot Readiness Barrier
        self._boot_time = time.time()
        self.is_boot_ready = False
        self.daily_rhythm = DailyRhythmEngine(self.db, self._boot_time, self.bus)
        self.environment_guardian = EnvironmentGuardian(self.bus)

        # Predictive & Anticipatory Ambient Companion Subsystems
        self.predictive_engine = PredictiveEngine(self.db_writer, self.bus)
        self.digital_twin = RoomDigitalTwin(self.bus)
        self.relationship_graph = RelationshipGraph(self.bus)
        self.tiny_world = TinyWorldSimulator()
        self.intruder_sentinel = IntruderSentinel(self.bus)
        self.find_my_helper = FindMyHelper(self.bus)

        # Biological Clocks & Daily Rhythms
        self.biological_time = BiologicalTimeEngine(self.bus)

        # Autonomous Platform Services (Kernel Supervisor, Storage Manager, Developer Console)
        self.kernel_supervisor = KernelSupervisor(self.bus)
        self.storage_manager = StorageManager(self.db_writer)
        self.developer_console = DeveloperConsole()
        self.weekly_digest = WeeklyDigestEngine(self.db, self.db_writer, self.bus)

        # Formal OS State Machine, Metrics Engine & Object Search Engine
        self.os_state_machine = OSStateMachine(self.bus)
        self.metrics_engine = MetricsEngine()
        self.hardware_control = HardwareControl(self.bus)
        self.object_search = ObjectSearchEngine(self.digital_twin)
        self.silence_philosophy = SilencePhilosophyEngine(self.bus, self)
        self.expression.silence_philosophy = self.silence_philosophy

        # Alive-Feeling Subsystems (Micro-Expressions, Reunion, Sound Memory)
        self.micro_expression = MicroExpressionEngine(self.bus)
        self.reunion_awareness = ReunionAwarenessEngine(self.bus)
        self.farewell_awareness = FarewellAwarenessEngine(self.bus)
        self.sound_memory = SoundMemoryEngine(self.bus)
        self.voice_familiarity = VoiceFamiliarityEngine(self.bus)
        self._last_water_reminder = time.time()
        self._last_break_reminder = time.time()
        self._last_eyestrain_reminder = time.time()
        self._last_work_hours_check = time.time()
        self._greeted_today = False
        self._last_sleep_reminder = 0.0
        self._room_brightness = "normal"

        # Subscribe to command events from voice service
        self.bus.subscribe("CommandParsed", self._handle_command)
        self.bus.subscribe("FaceCaptured", self._handle_face_captured)
        self.bus.subscribe("BrightnessChanged", self._handle_brightness)

        # Subscribe to dead health/posture events
        self.bus.subscribe("MealWindowMissed", self._handle_meal_missed)
        self.bus.subscribe("PostureStagnant", self._handle_posture_stagnant)
        self.bus.subscribe("ForwardHeadCreepDetected", self._handle_head_creep)

    def _register_default_skills(self) -> None:
        self.skill_manager.register_skill(WeatherSkill())
        self.skill_manager.register_skill(ClockSkill())
        self.skill_manager.register_skill(NewsSkill())

    def start(self) -> None:
        self.event_logger.attach()
        self.lifecycle.boot()

        # Start hardware services
        if self.camera_service:
            self.camera_service.start()
        if self.voice_service:
            self.voice_service.start()

        self.kernel_supervisor.start()
        self.metrics_engine.start()
        self.hardware_control.start()
        self.scheduler.start()

        # Set boot readiness barrier to True after all subsystems have loaded
        self.is_boot_ready = True

    def stop(self) -> None:
        # Stop hardware services
        if self.camera_service:
            self.camera_service.stop()
        if self.voice_service:
            self.voice_service.stop()

        self.db_writer.stop()
        self.lifecycle.shutdown()
        self.event_logger.detach()
        self.db.close()

    @staticmethod
    def _get_time_of_day() -> str:
        """Resolve the real local time into a time-of-day category string."""
        hour = datetime.now().hour
        if 6 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"

    def life_loop_tick(self, delta_time: float = 0.5) -> Dict[str, Any]:
        """
        Single tick of the continuous Life Loop with per-step exception isolation & tick budget timing.
        """
        if not self.is_boot_ready:
            return {}

        tick_start = time.time()
        now = tick_start
        time_of_day = self._get_time_of_day()
        personality_state = {}
        
        # Weekly digest check
        self.weekly_digest.check_due()
        behavior_state = {}

        # Step 1: Personality Decay
        try:
            personality_state = self.personality.tick(time_of_day)
        except Exception as e:
            print(f"[Pixie.Kernel] Step 1 (Personality) error: {e}")

        # Step 2: Behavior State Machine
        try:
            qualitative_state = personality_state.get("state", "idle")
            behavior_state = self.behavior.update(
                qualitative_state=qualitative_state,
                time_of_day=time_of_day,
            )
        except Exception as e:
            print(f"[Pixie.Kernel] Step 2 (Behavior) error: {e}")

        # Step 3: Routine Scheduler
        try:
            self.scheduler.check_schedule()
        except Exception as e:
            print(f"[Pixie.Kernel] Step 3 (Scheduler) error: {e}")

        # Step 4: Companion Care Reminders
        try:
            self._check_companion_reminders(now, time_of_day, personality_state)
        except Exception as e:
            print(f"[Pixie.Kernel] Step 4 (Reminders) error: {e}")

        # Step 5: Coder Guardian & Goal Engine
        try:
            protect_score = self.coder_guardian.evaluate_protect_body_goal(now)
            goals = self.goal_engine.evaluate_goals(
                energy=self.personality.energy,
                sleepiness=self.personality.sleepiness,
                curiosity=self.personality.curiosity,
                user_present=self.world_model.state["user_present"],
                is_quiet_hours=self.world_model.state["is_quiet_hours"],
                wellness_score=self.world_model.state["wellness_score"],
                protect_body_score=protect_score,
            )
        except Exception as e:
            print(f"[Pixie.Kernel] Step 5 (GoalEngine) error: {e}")

        # Step 6: Daily Rhythm & Meal Skip Check
        try:
            self.daily_rhythm.check_daily_rhythm(now)
        except Exception as e:
            print(f"[Pixie.Kernel] Step 6 (DailyRhythm) error: {e}")

        # Step 7: Micro-Expression Engine (alive-feeling movements)
        micro_events = {}
        try:
            qualitative_state = personality_state.get("state", "idle")
            micro_events = self.micro_expression.tick(
                now=now,
                qualitative_state=qualitative_state,
                room_brightness=self.world_model.state.get("room_brightness", "normal"),
                user_present=self.world_model.state.get("user_present", False),
                user_in_flow=getattr(self, "_user_in_flow", False),
                curiosity=self.personality.curiosity,
                energy=self.personality.energy,
                sleepiness=self.personality.sleepiness,
            )
        except Exception as e:
            print(f"[Pixie.Kernel] Step 7 (MicroExpression) error: {e}")

        # Check tick duration budget (alert if > 500ms)
        tick_duration = time.time() - tick_start
        if tick_duration > 0.500:
            print(f"[Pixie.Kernel] Tick duration exceeded 500ms budget: {round(tick_duration*1000, 1)}ms")

        return {
            "personality": personality_state,
            "behavior": behavior_state,
            "tick_duration_ms": round(tick_duration * 1000.0, 1),
            "time_of_day": time_of_day,
            "brightness": self._room_brightness,
            "world_model": self.world_model.get_summary(),
            "micro_expressions": micro_events,
            "timestamp": now,
        }

    def _check_companion_reminders(self, now: float, time_of_day: str, personality_state: Dict[str, Any]) -> None:
        """
        The companion care system. This is what makes Pixie feel alive and caring.
        """
        hour = datetime.now().hour

        # --- Good Morning Greeting (once per boot) ---
        if not self._greeted_today:
            self._greeted_today = True
            if 6 <= hour < 12:
                greeting = "...Good morning! Ready for a new day together."
            elif 12 <= hour < 17:
                greeting = "...Good afternoon! I'm here if you need me."
            elif 17 <= hour < 21:
                greeting = "...Good evening! Let's wind down together."
            else:
                greeting = "...Hey, it's late. Don't forget to rest soon."

            self.expression.express(
                emotion="happy",
                speech_text=greeting
            )

        # --- Water Reminder (every 45 minutes) ---
        if now - self._last_water_reminder >= 2700:  # 45 min
            self._last_water_reminder = now
            self.bus.publish(Event(
                event_type=EventTypes.WATER_REMINDER,
                payload={"speech": "...Hey, have you had some water recently? Stay hydrated!"},
                source="kernel.companion"
            ))
            self.expression.express(
                emotion="concerned",
                speech_text="...Hey, have you had some water recently? Stay hydrated!"
            )

        # --- Break / Stretch Reminder (every 90 minutes) ---
        if now - self._last_break_reminder >= 5400:  # 90 min
            self._last_break_reminder = now
            self.expression.express(
                emotion="concerned",
                speech_text="...You've been at it for a while. Maybe stretch your legs?"
            )

        # --- Eye Strain 20-20-20 Rule (every 20 minutes) ---
        if now - self._last_eyestrain_reminder >= 1200:  # 20 min
            self._last_eyestrain_reminder = now
            self.expression.express(
                emotion="relaxed",
                speech_text="...Look at something 20 feet away for 20 seconds. Your eyes will thank you."
            )

        # --- Sleep Reminder (after 11 PM, every 30 minutes) ---
        if hour >= 23 or hour < 5:
            if now - self._last_sleep_reminder >= 1800:  # 30 min
                self._last_sleep_reminder = now
                self.expression.express(
                    emotion="sleepy",
                    speech_text="...It's really late. You should get some rest. I'll be here tomorrow."
                )

        # --- Work Hours Awareness (every 2 hours) ---
        if now - self._last_work_hours_check >= 7200:  # 2 hours
            self._last_work_hours_check = now
            hours_active = (now - self._boot_time) / 3600.0
            if hours_active >= 2.0:
                self.expression.express(
                    emotion="thinking",
                    speech_text=f"...You've been working for {hours_active:.0f} hours. Take care of yourself."
                )

    # =========================================================================
    # DEAD EVENT HANDLERS (Health & Posture)
    # =========================================================================
    
    def _handle_meal_missed(self, event: Event) -> None:
        """Fired by DailyRhythmEngine when a meal window passes without the user leaving the desk."""
        initiative = self.initiative_engine.should_speak(
            action_importance=80.0,
            priority_tier=2, # HEALTH
            is_dnd_active=self.world_model.state.get("is_dnd_active", False)
        )
        if initiative["should_speak"]:
            self.expression.express(emotion="concerned", speech_text="...You worked right through that meal window. Don't forget to eat!")

    def _handle_posture_stagnant(self, event: Event) -> None:
        """Fired by CoderGuardian when the user's posture is completely static for 45+ minutes."""
        duration = event.payload.get("duration_minutes", 45)
        initiative = self.initiative_engine.should_speak(
            action_importance=85.0,
            priority_tier=1, # SAFETY (punches through DND)
            is_dnd_active=self.world_model.state.get("is_dnd_active", False)
        )
        if initiative["should_speak"]:
            self.expression.express(emotion="concerned", speech_text=f"...You've been perfectly still for {duration} minutes. Please stretch your back.")

    def _handle_head_creep(self, event: Event) -> None:
        """Fired by CoderGuardian when the user's face size increases significantly (leaning in)."""
        initiative = self.initiative_engine.should_speak(
            action_importance=75.0,
            priority_tier=2, # HEALTH
            is_dnd_active=self.world_model.state.get("is_dnd_active", False)
        )
        if initiative["should_speak"]:
            self.expression.express(emotion="concerned", speech_text="...You're leaning really close to the screen. Watch your posture.")

    # =========================================================================
    # COMMAND HANDLING — Voice commands from offline Vosk STT
    # =========================================================================

    def _handle_command(self, event: Event) -> None:
        """Route parsed voice commands to appropriate handlers."""
        intent = event.payload.get("intent", {})
        intent_type = intent.get("intent", "UNKNOWN")
        payload = intent.get("payload", {})
        original_text = event.payload.get("text", "")

        print(f"[Pixie.Brain] Command: {intent_type} | Text: '{original_text}'")

        if intent_type == "GREETING":
            self.expression.express(emotion="happy", speech_text="...Hello! Nice to see you.")

        elif intent_type == "SELF_INTRO":
            self.expression.express(
                emotion="proud",
                speech_text="...I am Pixie, your personal companion. I live here to keep you company."
            )

        elif intent_type == "STATUS_CHECK":
            state = self.personality.qualitative_state
            energy = round(self.personality.energy)
            self.expression.express(
                emotion="happy",
                speech_text=f"...I'm feeling {state} right now. My energy is at {energy} percent."
            )

        elif intent_type == "WEATHER":
            result = self.skill_manager.dispatch_event(Event(
                event_type="WeatherRequested", source="voice"
            ))
            speech = "...It's a nice day outside." if not result else result.get("summary", "...")
            self.expression.express(emotion="happy", speech_text=speech)

        elif intent_type == "TIME":
            now = datetime.now()
            time_str = now.strftime("%I:%M %p")
            self.expression.express(
                emotion="relaxed",
                speech_text=f"...It's currently {time_str}."
            )

        elif intent_type == "NEWS":
            self.expression.express(
                emotion="curious",
                speech_text="...Here are today's headlines: Technology continues to advance rapidly."
            )

        elif intent_type == "REGISTER_PERSON":
            name = payload.get("name", "Friend")
            relationship = payload.get("relationship", "friend")
            self.expression.express(
                emotion="excited",
                speech_text=f"...Nice to meet you, {name}! Let me remember your face."
            )
            # Trigger face capture from camera service
            if self.camera_service:
                self.camera_service.request_face_capture(name)
                # Register in database
                self.people_manager.register_person(name, relationship)
            else:
                self.expression.express(
                    emotion="concerned",
                    speech_text=f"...I'd love to remember you, {name}, but my camera isn't working right now."
                )

        elif intent_type == "FORGET_PERSON":
            name = payload.get("name", "")
            if name:
                from database.repositories import PeopleRepository
                repo = PeopleRepository(self.db)
                person = repo.get_person_by_name(name)
                if person:
                    pid = person["id"]
                    # Remove from face database index
                    self.people_manager.face_db.remove_embedding(pid)
                    # Delete from database tables
                    repo.delete_person_by_name(name)
                    self.expression.express(
                        emotion="relaxed",
                        speech_text=f"...I have deleted {name}'s face and profile records from my memory."
                    )
                else:
                    self.expression.express(
                        emotion="confused",
                        speech_text=f"...I don't have any saved record for {name} to delete."
                    )
            else:
                self.expression.express(
                    emotion="confused",
                    speech_text="...Who would you like me to forget?"
                )

        elif intent_type == "REMEMBER":
            content = payload.get("content", "")
            if content:
                self.episodic_memory.log_episode(
                    subject="owner",
                    summary=content,
                    importance=0.7
                )
                self.expression.express(
                    emotion="happy",
                    speech_text=f"...Got it! I'll remember that: {content}."
                )
            else:
                self.expression.express(
                    emotion="confused",
                    speech_text="...Remember what? I didn't catch that."
                )

        elif intent_type == "RECALL":
            from database.repositories import MemoryRepository
            repo = MemoryRepository(self.db)
            memories = repo.list_memories(category="episode", limit=5)
            if memories:
                latest = memories[0]
                content = latest.get("content", "something")
                self.expression.express(
                    emotion="thinking",
                    speech_text=f"...I remember: {content}."
                )
            else:
                self.expression.express(
                    emotion="thinking",
                    speech_text="...Hmm, I don't have any memories stored yet. Tell me something to remember!"
                )

        elif intent_type == "IDENTITY":
            from database.repositories import PeopleRepository
            repo = PeopleRepository(self.db)
            people = repo.list_people(limit=1)
            if people:
                person = people[0]
                name = person.get("name", "Friend")
                rel = person.get("relationship", "friend")
                self.expression.express(
                    emotion="happy",
                    speech_text=f"...You're {name}, my {rel}! I know you."
                )
            else:
                self.expression.express(
                    emotion="curious",
                    speech_text="...I don't know your name yet. Tell me! Say: Hey Pixie, my name is..."
                )

        elif intent_type == "WORK_TIMER":
            hours = (time.time() - self._boot_time) / 3600.0
            if hours < 1:
                minutes = int(hours * 60)
                self.expression.express(
                    emotion="relaxed",
                    speech_text=f"...You've been here for about {minutes} minutes."
                )
            else:
                self.expression.express(
                    emotion="thinking",
                    speech_text=f"...You've been working for about {hours:.1f} hours."
                )

        elif intent_type == "SLEEP":
            self.expression.express(
                emotion="sleepy",
                speech_text="...Good night! Sweet dreams. I'll keep watch while you sleep."
            )

        elif intent_type == "WAKE":
            self.expression.express(
                emotion="excited",
                speech_text="...Good morning! I'm awake and ready! Let's have a great day."
            )

        elif intent_type == "TIMER":
            duration = payload.get("duration", 60)
            mins = int(duration / 60)
            self.expression.express(
                emotion="happy",
                speech_text=f"...Timer set for {mins} minutes. I'll let you know!"
            )
            # Schedule a timer event (simplified — uses threading.Timer)
            import threading
            def _timer_done():
                self.expression.express(
                    emotion="excited",
                    speech_text=f"...Time's up! Your {mins} minute timer is done."
                )
            threading.Timer(duration, _timer_done).start()

        else:
            self.expression.express(
                emotion="confused",
                speech_text="...Hmm, I'm not sure what you mean. Could you say that again?"
            )

    # =========================================================================
    # FACE CAPTURE HANDLING — Person registration from camera
    # =========================================================================

    def _handle_face_captured(self, event: Event) -> None:
        """Handle a captured face embedding from the camera service."""
        name = event.payload.get("name", "Unknown")
        embedding = event.payload.get("embedding", [])

        if not embedding:
            return

        # Get or create person in database
        from database.repositories import PeopleRepository
        repo = PeopleRepository(self.db)
        people = repo.list_people(limit=100)
        person_id = None

        for p in people:
            if p.get("name", "").lower() == name.lower():
                person_id = p["id"]
                break

        if person_id is None:
            person_id = repo.add_person(name, "friend")

        # Store the face embedding
        self.people_manager.face_db.store_embedding(person_id, embedding)

        # Log the event
        self.episodic_memory.log_episode(
            subject=name,
            summary=f"Registered {name}'s face. I can now recognize them.",
            importance=0.9
        )

        self.expression.express(
            emotion="happy",
            speech_text=f"...I've learned your face, {name}! I'll recognize you next time."
        )

        print(f"[Pixie.Brain] Face registered: {name} (person_id={person_id}, embedding_dims={len(embedding)})")

    # =========================================================================
    # BRIGHTNESS HANDLING — Environmental awareness
    # =========================================================================

    def _handle_brightness(self, event: Event) -> None:
        """React to room brightness changes."""
        level = event.payload.get("level", "normal")
        old_level = self._room_brightness
        self._room_brightness = level

        if old_level != level:
            if level == "dark":
                self.expression.express(
                    emotion="sleepy",
                    speech_text="...It's getting dark in here. Should I get ready for bed?"
                )
            elif level == "dim":
                self.expression.express(
                    emotion="relaxed",
                    speech_text="...The lighting is quite dim. Is everything okay?"
                )
            elif level == "bright" and old_level in ("dark", "dim"):
                self.expression.express(
                    emotion="happy",
                    speech_text="...Oh, the lights are on! Good to see you."
                )

    # =========================================================================
    # PERSON ARRIVAL — End-to-End scenario
    # =========================================================================

    def process_person_arrival(self, person_id: int, feature_vector: List[float]) -> Dict[str, Any]:
        """End-to-End Person Arrival Scenario Integration Chain."""
        ident = self.people_manager.identify_face(feature_vector)
        name = ident["name"] if ident else "Visitor"

        visit_res = self.learning_engine.process_person_visit(person_id, feature_match_score=0.94)

        self.attention_engine.evaluate(
            presence="person_entered",
            is_typing=False,
            cursor_pos={"x": 0.0, "y": 0.0},
            mouse_active=False,
            face_pos={"center_x": 0.0, "center_y": 0.0},
            is_eye_contact=True
        )

        exp_res = self.expression.express_blend(
            weights={"happy": 0.6, "curious": 0.4},
            speech_text=visit_res.get("greeting", f"...Welcome back, {name}.")
        )

        self.episodic_memory.log_episode(
            subject=name,
            summary=f"{name} arrived at workspace. Greeting delivered.",
            importance=0.85
        )

        return {
            "person": visit_res,
            "expression": exp_res,
        }


def main():
    engine = PixieEngine()
    engine.start()

    def signal_handler(sig, frame):
        print("\nInterrupt signal received. Shutting down Pixie-Robo...")
        engine.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    print("Pixie-Robo Kernel is running. Press Ctrl+C to stop.")
    try:
        while engine.lifecycle.is_running:
            engine.life_loop_tick(delta_time=0.5)
            time.sleep(0.5)
    except KeyboardInterrupt:
        engine.stop()

if __name__ == "__main__":
    main()
