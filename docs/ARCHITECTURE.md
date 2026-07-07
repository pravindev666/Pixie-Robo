# Pixie-Robo Architecture Specification (v1.0 Frozen Baseline)

## 1. High-Level Modular Taxonomy

Pixie-Robo separates perception, cognition, expression, and social identity into dedicated, lightweight subsystems running on local hardware:

```text
Pixie-Robo OS

├── eyes/                      ← Visual perception sensors & tracking
│   ├── camera.py              ← Local frame capture
│   ├── motion.py              ← Frame difference motion detector
│   ├── face_detector.py       ← BlazeFace / OpenCV face detector
│   ├── face_tracker.py        ← Face coordinate tracker
│   ├── eye_contact.py         ← Gaze alignment evaluator
│   └── vision_memory.py       ← Lightweight vision state buffer
│
├── ears/                      ← Audio perception sensors & speech
│   ├── microphone.py          ← Audio stream capture
│   ├── vad.py                 ← Voice Activity Detection
│   ├── wake_word.py           ← Wake word provider interface
│   ├── speech.py              ← Pluggable STT engine
│   ├── commands.py            ← Grammar-based command parser
│   └── speaker_memory.py      ← Speaker embedding index
│
├── brain/                     ← Cognitive & learning kernel
│   ├── kernel/                ← System lifecycle & ticker loop
│   ├── personality.py         ← Numeric drive decay (energy, sleepiness, mood)
│   ├── behavior.py            ← State machine (Waking, Idle, Observing, Sleeping)
│   ├── decision.py            ← Action evaluator & priority selector
│   ├── learning.py            ← Confidence scoring & habit adaptation
│   └── memory.py              ← Subdivided cognitive memory
│
├── people/                    ← Social identity & relationship manager
│   ├── person.py              ← Person metadata profile
│   ├── face_database.py       ← Compact 512-byte face embedding index
│   ├── speaker_database.py    ← Speaker voice profile index
│   ├── relationship_manager.py← Family, friend, owner role manager
│   ├── greetings.py           ← Contextual greeting generator
│   └── visit_history.py       ← Visit timestamps & routine statistics
│
└── body/                      ← Living character frontend renderer
    ├── animation.py           ├── Physics springs & breathing
    ├── expressions.py         ├── Action unit blending & ear matrix
    ├── voice.py               ├── Speech bubble & audio cue output
    └── renderer.py            └── Canvas HTML5 renderer
```

---

## 2. Non-LLM Social World Model Data Format

Pixie stores **zero raw video or audio files**. All social memories are stored as compact metadata in `database/pixie.db`:

```json
{
  "person_id": 1,
  "name": "Dad",
  "relationship": "father",
  "confidence": 0.94,
  "visit_count": 823,
  "usual_arrival_time": "08:05",
  "preferred_greeting": "...Welcome back, Dad.",
  "preferences": {
    "drink": "Tea"
  },
  "face_embedding_size_bytes": 512
}
```

This ensures RAM and disk usage remain lightweight on modest hardware (LT777).
