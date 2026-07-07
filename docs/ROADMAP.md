# Pixie-Robo OS Roadmap — Behavior Phase

> **Architecture Status**: v1.0 FROZEN
> **Focus**: Behavior, Refinement, Memory & Platform RC1

---

## Behavior Phase Roadmap

- [x] **Milestone 1**: Boot & OS Skeleton (Kernel, Event Bus, SQLite Database, Multi-file Logging)
- [x] **Milestone 2**: Living Character Engine (Organic breathing, variable blinking, ear twitches, posture shifts, time-of-day awareness, boot wake-up sequence)
- [x] **Milestone 3**: Desktop & Environmental Awareness (Mouse cursor tracking, typing focus mode, presence meter)
- [x] **Milestone 4**: Character Expressiveness & Multi-Modal Output (Articulated ear position matrix, pupil dilation, head tilt/nod/shake, ambient sound cues, soft speech, expression blending)
- [x] **Milestone 5A**: Workspace Motion & Presence Awareness (Frame-difference motion detection, person entered/left events)
- [x] **Milestone 5B**: Face Tracking Engine (Face detection, gaze tracking, eye contact events, smooth spring-interpolated head follow)
- [x] **Milestone 5C**: Probabilistic Face Memory & Learning Engine (`learning/` confidence decay, relationship engine, trust evolution, custom greetings e.g., "...Welcome back, Dad.")
- [ ] **Pixie OS v1.0 Release Candidate (RC1)**: Subdivided Cognitive Memory (`memory/working/`, `memory/episodic/`, `memory/semantic/`, `memory/habits/`, `memory/preferences/`), long-running stability (< 300MB RAM, low CPU), 8-hour desktop desk test.
- [ ] **Phase B**: Skills Ecosystem (Weather, Calendar, Spotify, Clock, Timer, Phone Bridge)
- [ ] **Phase C**: Android Companion App & LT777 Firmware Packaging
- [ ] **Phase D**: Real-world Hardware Sensors & Voice Conversation

---

### Pixie RC1 Acceptance & Stability Criteria
1. **Clean Lifecycle**: Boots cleanly and shuts down gracefully without leftover tasks.
2. **Organic Motion**: Breathing, blinking, posture sways, and ear twitches remain continuous and non-repetitive (> 5 min unique variance).
3. **Smooth Attention**: Mouse cursor & face tracking follow targets with biological latency and spring interpolation.
4. **Identity Learning**: Probabilistic identity recognition adapts greeting phrases (`"...Welcome back, Dad."`).
5. **Subdivided Cognitive Memory**: Working, Episodic, Semantic, Habit, Preference, and Relationship repositories operate cleanly.
6. **Efficiency & Stability**: Low CPU usage and RAM footprint < 300 MB over 8-hour continuous simulation runs.
