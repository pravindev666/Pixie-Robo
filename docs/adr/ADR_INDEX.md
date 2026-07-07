# 📄 Pixie-Robo Architecture Decision Records (ADRs)

> **Architectural choices documented for long-term production clarity.**

---

## ADR-001: Selection of SQLite for Multi-Tiered Memory Persistence

- **Status:** APPROVED
- **Context:** Pixie runs 100% offline on low-power hardware (2GB RAM). It requires multi-tiered memory storage (Working, Short-Term, Episodic, Semantic, Relationship Graph, Provenance Archive).
- **Decision:** Use single-file embedded SQLite (`database/pixie.db`) wrapped with a single-threaded asynchronous writer queue (`DBWriter`).
- **Consequences:** Zero external database server dependencies, extremely low memory footprint (<5MB RAM), and guaranteed zero concurrency locking errors via the `DBWriter` queue.

---

## ADR-002: Thread-Safe EventBus Dispatch Queue Pattern

- **Status:** APPROVED
- **Context:** Multiple background threads (Camera cortex, Vosk STT, Routine scheduler, WebSocket server) fire sensory domain events concurrently. Direct subscriber calls would create race conditions and deadlocks.
- **Decision:** All sensory domain events are published to a thread-safe Queue processed synchronously on a single EventBus dispatch thread.
- **Consequences:** Subsystems remain strictly decoupled ("trains on separate tracks"), eliminating state mutation race conditions.

---

## ADR-003: 5 FPS OpenCV CPU Haar Cascade vs Heavy Neural Nets

- **Status:** APPROVED
- **Context:** Dedicated LT777 hardware features a low-power Intel Atom x5-Z8350 CPU with 2GB RAM. Running 30 FPS Deep Learning neural nets (like MediaPipe or YOLO) consumes >80% CPU and >500MB RAM.
- **Decision:** Throttle camera sampling to 5 FPS and use lightweight CPU Haar Cascade face detection + 128-dim LBP face vectors + motion blob zone heuristics.
- **Consequences:** Reduces vision cortex CPU utilization to <5% and RAM footprint to ~35MB, leaving ample headroom for the companion kernel.

---

## ADR-004: Strict No-LLM Constraint for Ambient Companionship

- **Status:** APPROVED
- **Context:** Large Language Models (LLMs) require cloud APIs or high-end GPU hardware, introduce latency (1-3 seconds per response), and risk non-deterministic hallucinated responses.
- **Decision:** Pixie operates 100% offline using deterministic rule engines, competing goal utility scoring, and lightweight decision tree simulation (`TinyWorldSimulator`).
- **Consequences:** Zero API cost, zero cloud privacy leakage, instant response latency (<50ms), and 100% reliable offline operation.

---

## ADR-005: 4-Tier Priority Arbitration & Inter-Nudge Cooldown

- **Status:** APPROVED
- **Context:** Independent behavior subsystems (Coder Guardian, Daily Rhythm, Environment Guardian) fanning into the initiative filter risk nudge stacking (posture + water + meal skip firing at once).
- **Decision:** Implement a 4-Tier Priority Arbitration Hierarchy (`SAFETY` > `HEALTH` > `HOUSEHOLD_SOCIAL` > `INFORMATIONAL`) with a 10-minute inter-nudge cooldown.
- **Consequences:** `SAFETY` tier actions (90-min posture override & 120-min forced hydration) punch through DND Focus Mode and cooldowns, while lower tier health nudges are cleanly spaced out.
