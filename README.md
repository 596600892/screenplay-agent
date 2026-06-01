# ScreenplayAgent

**AI-powered screenplay writing and storyboard generation agent**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

ScreenplayAgent is an intelligent, programmatic toolkit for generating professional screenplays, developing characters, crafting dialogue, and translating storyboards into video production assets. It integrates with MoneyPrinterTurbo for fully automated video scene generation from screenplay content.

---

## Features

- **Script Generation** — Generate full screenplays from loglines, prompts, or story concepts
- **Scene Breakdown** — Deconstruct scenes into settings, actions, character beats, and visual keywords
- **Character Development** — Build detailed character profiles with arcs, motivations, and voice
- **Dialogue Optimization** — Polish dialogue for natural cadence, subtext, and dramatic tension
- **Story Structure** — Apply 3-act structure, Hero's Journey, or Save the Cat beat sheets
- **Screenplay Formatting** — Export to standard Hollywood screenplay format (industry-standard)
- **Video Bridge** — Convert scenes into visual keywords, composition notes, and stock footage queries for MoneyPrinterTurbo

---

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/596600892/screenplay-agent.git
cd screenplay-agent

# Install dependencies
pip install -r requirements.txt

# Install the package in editable mode
pip install -e .
```

### Basic Usage

```python
from screenplay_agent.core import ScreenplayEngine

# Initialize the engine
engine = ScreenplayEngine(provider="openai", api_key="sk-...")

# Generate a screenplay from a logline
screenplay = engine.generate_screenplay(
    logline="A washed-up detective discovers a time-loop conspiracy buried in cold cases.",
    acts=3,
    pages_per_act=30,
)

# Export to standard screenplay format
print(screenplay.format())

# Access individual scenes
for scene in screenplay.scenes:
    print(f"SCENE {scene.number}: {scene.heading}")
    print(scene.action)
    for line in scene.dialogue:
        print(f"  {line.character.upper()} — {line.text}")
```

### Video Generation Bridge

```python
from screenplay_agent.video_bridge import VideoBridge
from screenplay_agent.core import ScreenplayEngine

engine = ScreenplayEngine(...)
bridge = VideoBridge(engine=engine)

# Convert a screenplay into video production assets
storyboard = bridge.scene_to_storyboard(screenplay.scenes[0])
print(storyboard.visual_keywords)   # ["rainy alley", "neon sign", "trench coat"]
print(storyboard.mood)               # "noir, suspenseful, low-key lighting"

# Generate a full video script for MoneyPrinterTurbo
video_script = bridge.to_video_script(screenplay)
video_script.export("my_film_video_script.json")
```

---

## API Reference

### ScreenplayEngine

| Method | Description |
|---|---|
| `generate_screenplay(logline, acts, pages_per_act)` | Generate full screenplay from a concept |
| `generate_scene(prompt, context)` | Generate a single scene |
| `develop_character(name, archetype, traits)` | Create or deepen a character profile |
| `write_dialogue(character_a, character_b, topic, tone)` | Generate dialogue exchanges |
| `apply_structure(scenes, structure_type)` | Rearrange scenes into a narrative structure |
| `format_screenplay(screenplay)` | Output as standard screenplay text |

### VideoBridge

| Method | Description |
|---|---|
| `scene_to_storyboard(scene)` | Extract visual keywords and composition notes |
| `to_video_script(screenplay)` | Full video production script for MoneyPrinterTurbo |
| `search_keywords(scene)` | Pexels/stock footage search terms |
| `composition_suggestions(scene)` | Camera angles, lighting, transitions |

### Structures Supported

- `three_act` — Setup, Confrontation, Resolution
- `hero_journey` — 12 stages from Ordinary World to Return with Elixir
- `save_the_cat` — Blake Snyder's 15-beat method

---

## Examples

See the [examples](examples/) directory:

```bash
python examples/generate_screenplay.py --logline "A chef time-travels through food memories" --acts 3
```

---

## Integration: MoneyPrinterTurbo

ScreenplayAgent bridges creative writing with automated video production. The `VideoBridge` module:

1. Parses screenplay scenes into **visual keywords** (suitable for Pexels, Pixabay, Unsplash)
2. Extracts **mood/lighting descriptors** for AI video generation
3. Suggests **composition and camera motion** for each scene
4. Outputs a structured JSON script consumable by MoneyPrinterTurbo's video pipeline

```python
from screenplay_agent.video_bridge import VideoBridge

bridge = VideoBridge()
video_script = bridge.from_screenplay_file("my_screenplay.fountain")
bridge.export_to_moneypricnerturbo(video_script, "output_video_config.json")
```

---

## Development

```bash
# Run tests
pytest tests/

# Format code
black screenplay_agent/

# Lint
ruff screenplay_agent/
```

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## Acknowledgements

- [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) — automated video generation
- [Fountain](https://fountain.io/) — plain-text screenplay markup inspiration
