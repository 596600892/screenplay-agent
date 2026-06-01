"""test_core.py — Unit tests for the screenplay-agent core engine.

核心引擎单元测试。

Tests cover:
- ScreenplayEngine initialization and generation
- Scene, Character, Dialogue data models
- Story structure application
- Screenplay formatting and serialization
- Video bridge scene translation
"""

import json
import os
import sys
import tempfile
import pytest

# Ensure the package is importable
# 确保包可导入
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from screenplay_agent.core import (
    ScreenplayEngine,
    Screenplay,
    Scene,
    Character,
    Dialogue,
    StoryStructure,
    STRUCTURE_BEATS,
    _make_heading,
    _wrap_text,
)
from screenplay_agent.video_bridge import VideoBridge, VideoScript, StoryboardScene


# ======================================================================
# Fixtures
# 测试夹具
# ======================================================================


@pytest.fixture
def engine() -> ScreenplayEngine:
    """Provide a ScreenplayEngine instance for tests.

    提供用于测试的 ScreenplayEngine 实例。"""
    return ScreenplayEngine(provider="local", temperature=0.5)


@pytest.fixture
def sample_characters() -> list[Character]:
    """Provide sample characters for tests.

    提供用于测试的示例角色。"""
    return [
        Character(
            name="Detective",
            age="40s",
            archetype="Hero",
            traits=["observant", "stubborn", "haunted"],
            motivation="Uncover the truth behind the cold case.",
            arc_description="From haunted isolation to trusting their instincts.",
            voice_style="clipped, weary",
        ),
        Character(
            name="The Stranger",
            age="50s",
            archetype="Shadow",
            traits=["mysterious", "charismatic", "calculating"],
            motivation="Protect the secret at all costs.",
            arc_description="The obstacle the hero must understand to move forward.",
            voice_style="smooth, cryptic",
        ),
    ]


@pytest.fixture
def sample_scene(sample_characters) -> Scene:
    """Provide a sample scene for tests.

    提供用于测试的示例场景。"""
    return Scene(
        number=1,
        heading="INT. DETECTIVE'S OFFICE - NIGHT",
        action="Rain streaks the window. The DETECTIVE sits at a cluttered desk, staring at a case file. The only light is a flickering desk lamp.",
        dialogue=[
            Dialogue(
                character="Detective",
                text="I've been over this file a hundred times. There's something I'm missing.",
                parenthetical="(rubbing temples)",
            ),
            Dialogue(
                character="The Stranger",
                text="Maybe you're looking at it from the wrong angle, detective.",
                parenthetical="(from the doorway)",
            ),
        ],
        characters=["Detective", "The Stranger"],
        mood="noir, tense",
        time_of_day="NIGHT",
        location="DETECTIVE'S OFFICE",
    )


@pytest.fixture
def sample_screenplay(sample_characters, sample_scene) -> Screenplay:
    """Provide a sample Screenplay for tests.

    提供用于测试的示例剧本。"""
    return Screenplay(
        title="The Cold Case Melody",
        logline="A washed-up detective discovers a time-loop conspiracy buried in cold cases.",
        author="Test Author",
        scenes=[sample_scene],
        characters=sample_characters,
        structure_type="three_act",
        page_estimate=1,
    )


# ======================================================================
# Data Model Tests
# 数据模型测试
# ======================================================================


class TestDataModels:
    """Test Character, Dialogue, Scene, and Screenplay models.

    测试角色、对白、场景和剧本数据模型。"""

    def test_character_defaults(self):
        """Character should have sensible defaults."""
        c = Character(name="Hero")
        assert c.name == "Hero"
        assert c.archetype == "Unknown"
        assert c.traits == []
        assert c.voice_style == "neutral"

    def test_character_full(self):
        """Character should store all provided fields."""
        c = Character(
            name="Sarah",
            age="30s",
            archetype="Mentor",
            traits=["wise", "patient"],
            motivation="Guide the next generation.",
            arc_description="Passes the torch.",
            voice_style="measured",
        )
        assert c.name == "Sarah"
        assert c.age == "30s"
        assert len(c.traits) == 2

    def test_dialogue_creation(self):
        """Dialogue should store speaker and text."""
        d = Dialogue(character="Hero", text="Hello world.", parenthetical="(waving)")
        assert d.character == "Hero"
        assert d.text == "Hello world."
        assert d.parenthetical == "(waving)"

    def test_dialogue_no_parenthetical(self):
        """Dialogue should allow empty parenthetical."""
        d = Dialogue(character="Hero", text="Hello.")
        assert d.parenthetical == ""

    def test_scene_defaults(self):
        """Scene should have sensible defaults."""
        s = Scene()
        assert s.number == 1
        assert s.heading == ""
        assert s.dialogue == []
        assert s.characters == []
        assert s.time_of_day == "DAY"

    def test_scene_full(self, sample_scene):
        """Scene should store all provided fields."""
        s = sample_scene
        assert s.number == 1
        assert "DETECTIVE'S OFFICE" in s.heading
        assert len(s.dialogue) == 2
        assert s.mood == "noir, tense"

    def test_screenplay_defaults(self):
        """Screenplay should have sensible defaults."""
        sp = Screenplay()
        assert sp.title == "Untitled Screenplay"
        assert sp.scenes == []
        assert sp.characters == []
        assert sp.page_estimate == 0

    def test_screenplay_full(self, sample_screenplay):
        """Screenplay should store all provided fields."""
        sp = sample_screenplay
        assert sp.title == "The Cold Case Melody"
        assert len(sp.scenes) == 1
        assert len(sp.characters) == 2

    def test_screenplay_format(self, sample_screenplay):
        """Screenplay.format() should return a non-empty formatted string."""
        formatted = sample_screenplay.format()
        assert isinstance(formatted, str)
        assert len(formatted) > 100
        assert "THE COLD CASE MELODY" in formatted
        assert "DETECTIVE" in formatted
        assert "THE STRANGER" in formatted

    def test_screenplay_serialization_roundtrip(self, sample_screenplay):
        """Screenplay should round-trip through to_dict/from_dict."""
        data = sample_screenplay.to_dict()
        restored = Screenplay.from_dict(data)
        assert restored.title == sample_screenplay.title
        assert restored.logline == sample_screenplay.logline
        assert len(restored.scenes) == len(sample_screenplay.scenes)
        assert restored.scenes[0].heading == sample_screenplay.scenes[0].heading
        assert restored.characters[0].name == sample_screenplay.characters[0].name
        assert restored.characters[0].archetype == sample_screenplay.characters[0].archetype

    def test_screenplay_json_roundtrip(self, sample_screenplay):
        """Screenplay should survive JSON serialization."""
        data = sample_screenplay.to_dict()
        json_str = json.dumps(data, indent=2)
        restored_data = json.loads(json_str)
        restored = Screenplay.from_dict(restored_data)
        assert restored.title == "The Cold Case Melody"
        assert restored.scenes[0].heading == "INT. DETECTIVE'S OFFICE - NIGHT"


# ======================================================================
# Utility Function Tests
# 工具函数测试
# ======================================================================


class TestUtilities:
    """Test formatting and utility functions.

    测试格式化和工具函数。"""

    def test_make_heading_basic(self):
        """_make_heading should generate a proper slug line."""
        heading = _make_heading("COFFEE SHOP", "DAY")
        assert heading == "INT. COFFEE SHOP - DAY"

    def test_make_heading_night(self):
        """_make_heading should handle NIGHT time."""
        heading = _make_heading("PARK", "NIGHT")
        assert heading == "INT. PARK - NIGHT"

    def test_make_heading_with_prefix(self):
        """_make_heading should respect existing INT./EXT. prefixes."""
        heading = _make_heading("EXT. BEACH", "DAY")
        assert heading == "EXT. BEACH - DAY"

    def test_make_heading_int_ext(self):
        """_make_heading should handle INT/EXT prefix."""
        heading = _make_heading("INT/EXT. CAR", "NIGHT")
        assert heading == "INT/EXT. CAR - NIGHT"

    def test_wrap_text_short(self):
        """_wrap_text should not wrap short text."""
        text = "Short line."
        wrapped = _wrap_text(text, width=55)
        assert wrapped == "Short line."

    def test_wrap_text_long(self):
        """_wrap_text should wrap long text at word boundaries."""
        text = "This is a very long sentence that should definitely be wrapped onto multiple lines when we apply the wrapping function."
        wrapped = _wrap_text(text, width=30)
        lines = wrapped.split("\n")
        assert len(lines) >= 2
        for line in lines:
            assert len(line) <= 30

    def test_wrap_text_empty(self):
        """_wrap_text should handle empty text."""
        assert _wrap_text("") == ""


# ======================================================================
# ScreenplayEngine Tests
# 核心引擎测试
# ======================================================================


class TestScreenplayEngine:
    """Test the ScreenplayEngine class.

    测试 ScreenplayEngine 类。"""

    def test_engine_init_default(self):
        """Engine should initialize with openai defaults."""
        e = ScreenplayEngine()
        assert e.provider == "openai"
        assert e.model == "gpt-4"
        assert e.temperature == 0.8

    def test_engine_init_local(self):
        """Engine should accept local provider."""
        e = ScreenplayEngine(provider="local", temperature=0.3)
        assert e.provider == "local"
        assert e.model == "local-model"
        assert e.temperature == 0.3

    def test_engine_init_anthropic(self):
        """Engine should accept anthropic provider."""
        e = ScreenplayEngine(provider="anthropic")
        assert e.provider == "anthropic"
        assert e.model == "claude-3-opus-20240229"

    def test_generate_scene_basic(self, engine):
        """generate_scene should return a Scene with heading and action."""
        scene = engine.generate_scene(prompt="A detective in a dark office")
        assert isinstance(scene, Scene)
        assert scene.number == 1
        assert scene.heading
        assert scene.action

    def test_generate_scene_with_characters(self, engine, sample_characters):
        """generate_scene should include dialogue when characters provided."""
        scene = engine.generate_scene(
            prompt="An interrogation in a dark room",
            characters=sample_characters,
        )
        assert len(scene.characters) == 2
        assert scene.dialogue

    def test_generate_scene_location_extraction(self, engine):
        """generate_scene should extract location from prompt."""
        scene = engine.generate_scene(prompt="A tense standoff at the beach at night")
        assert "BEACH" in scene.location or "beach" in scene.location.lower()
        assert scene.time_of_day == "NIGHT"

    def test_develop_character(self, engine):
        """develop_character should return a Character with arc."""
        c = engine.develop_character(name="Aragorn", archetype="Hero")
        assert c.name == "Aragorn"
        assert c.archetype == "Hero"
        assert "Aragorn" in c.arc_description

    def test_develop_character_minimal(self, engine):
        """develop_character should work with just a name."""
        c = engine.develop_character(name="Frodo")
        assert c.name == "Frodo"
        assert c.archetype == "Hero"  # default

    def test_develop_character_different_archetypes(self, engine):
        """develop_character should produce different arcs for different archetypes."""
        hero = engine.develop_character(name="Hero", archetype="Hero")
        shadow = engine.develop_character(name="Shadow", archetype="Shadow")
        assert hero.arc_description != shadow.arc_description

    def test_write_dialogue(self, engine, sample_characters):
        """write_dialogue should return dialogue between two characters."""
        dialogue = engine.write_dialogue(
            sample_characters[0],
            sample_characters[1],
            topic="the cold case",
            tone="tense",
        )
        assert len(dialogue) == 2
        assert dialogue[0].character == "Detective"
        assert dialogue[1].character == "The Stranger"
        assert "the cold case" in dialogue[0].text.lower()

    def test_generate_screenplay_basic(self, engine):
        """generate_screenplay should produce a complete Screenplay."""
        sp = engine.generate_screenplay(
            logline="A detective solves a mystery.",
            acts=3,
            scenes_per_act=4,
        )
        assert isinstance(sp, Screenplay)
        assert len(sp.scenes) == 12  # 3 * 4 (beat ratios sum to ~1.0)
        assert sp.characters
        assert sp.title

    def test_generate_screenplay_hero_journey(self, engine):
        """generate_screenplay should work with hero_journey structure."""
        sp = engine.generate_screenplay(
            logline="A hero's quest for the lost artifact.",
            acts=3,
            scenes_per_act=4,
            structure="hero_journey",
        )
        assert sp.structure_type == "hero_journey"
        assert len(sp.scenes) == 12  # 3 * 4

    def test_apply_structure(self, engine, sample_scene):
        """apply_structure should reorder scenes with beat annotations."""
        scenes = [sample_scene, sample_scene, sample_scene]
        arranged = engine.apply_structure(scenes, structure_type="three_act")
        assert len(arranged) == 3
        # All should be present
        assert all(s.heading for s in arranged)

    def test_format_screenplay(self, engine, sample_screenplay):
        """format_screenplay should return a formatted string."""
        formatted = engine.format_screenplay(sample_screenplay)
        assert isinstance(formatted, str)
        assert len(formatted) > 50

    def test_derive_characters_empty(self, engine):
        """_derive_characters should provide default characters for unknown loglines."""
        chars = engine._derive_characters("Something completely random happens.")
        assert len(chars) >= 2  # Should get default protagonist + antagonist

    def test_derive_characters_detective(self, engine):
        """_derive_characters should detect detective archetype."""
        chars = engine._derive_characters("A detective investigating a murder.")
        assert any(c.name == "Detective" for c in chars)

    def test_resolve_structure_three_act(self, engine):
        """_resolve_structure should map three_act to enum."""
        assert engine._resolve_structure("three_act") == StoryStructure.THREE_ACT

    def test_resolve_structure_hero_journey(self, engine):
        """_resolve_structure should map hero_journey to enum."""
        assert engine._resolve_structure("hero_journey") == StoryStructure.HERO_JOURNEY

    def test_resolve_structure_default(self, engine):
        """_resolve_structure should default to THREE_ACT for unknown."""
        assert engine._resolve_structure("invalid") == StoryStructure.THREE_ACT

    def test_derive_title(self, engine):
        """_derive_title should create a title from capitalized words."""
        title = engine._derive_title("A Broken Mirror in Paris")
        assert "Broken" in title or "Paris" in title


# ======================================================================
# VideoBridge Tests
# 视频桥接测试
# ======================================================================


class TestVideoBridge:
    """Test the VideoBridge class.

    测试 VideoBridge 类。"""

    @pytest.fixture
    def bridge(self) -> VideoBridge:
        return VideoBridge(default_duration=30)

    def test_scene_to_storyboard_basic(self, bridge, sample_scene):
        """scene_to_storyboard should produce a StoryboardScene."""
        sb = bridge.scene_to_storyboard(sample_scene)
        assert isinstance(sb, StoryboardScene)
        assert sb.scene_number == 1
        assert sb.visual_keywords
        assert sb.composition

    def test_scene_to_storyboard_keywords(self, bridge, sample_scene):
        """scene_to_storyboard should extract location and mood keywords."""
        sb = bridge.scene_to_storyboard(sample_scene)
        # Should have keywords from "noir, tense" mood and office location
        keywords_text = " ".join(sb.visual_keywords).lower()
        assert "office" in keywords_text or "desk" in keywords_text

    def test_scene_to_storyboard_composition(self, bridge, sample_scene):
        """scene_to_storyboard should suggest composition based on mood."""
        sb = bridge.scene_to_storyboard(sample_scene)
        # noir mood should trigger specific composition
        assert "dutch" in sb.composition.lower() or "low" in sb.composition.lower() or "chiaroscuro" in sb.composition.lower()

    def test_scene_to_storyboard_transitions(self, bridge, sample_scene):
        """scene_to_storyboard should suggest transitions."""
        sb = bridge.scene_to_storyboard(sample_scene)
        assert sb.transitions

    def test_to_video_script(self, bridge, sample_screenplay):
        """to_video_script should convert an entire screenplay."""
        vs = bridge.to_video_script(sample_screenplay)
        assert isinstance(vs, VideoScript)
        assert vs.title == "The Cold Case Melody"
        assert len(vs.scenes) == 1  # Our sample has 1 scene
        assert vs.total_duration == 30

    def test_video_script_to_dict(self, bridge, sample_screenplay):
        """VideoScript.to_dict should produce a serializable dict."""
        vs = bridge.to_video_script(sample_screenplay)
        data = vs.to_dict()
        assert data["title"] == "The Cold Case Melody"
        assert len(data["scenes"]) == 1
        assert "visual_keywords" in data["scenes"][0]

    def test_video_script_export(self, bridge, sample_screenplay):
        """VideoScript.export should write a JSON file."""
        vs = bridge.to_video_script(sample_screenplay)
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            tmp_path = f.name
        try:
            vs.export(tmp_path)
            with open(tmp_path, "r") as f:
                data = json.load(f)
            assert data["title"] == "The Cold Case Melody"
        finally:
            os.unlink(tmp_path)

    def test_search_keywords(self, bridge, sample_scene):
        """search_keywords should return keyword list."""
        keywords = bridge.search_keywords(sample_scene)
        assert isinstance(keywords, list)
        assert len(keywords) > 0

    def test_composition_suggestions(self, bridge, sample_scene):
        """composition_suggestions should return a string."""
        comp = bridge.composition_suggestions(sample_scene)
        assert isinstance(comp, str)
        assert len(comp) > 10

    def test_empty_scene(self, bridge):
        """VideoBridge should handle minimal scenes."""
        scene = Scene(number=1, heading="INT. ROOM - DAY")
        sb = bridge.scene_to_storyboard(scene)
        assert sb.visual_keywords  # Should still get defaults
        assert sb.composition


# ======================================================================
# StoryStructure Enum Tests
# 故事结构枚举测试
# ======================================================================


class TestStoryStructure:
    """Test StoryStructure enum and beat maps.

    测试 StoryStructure 枚举和节拍映射。"""

    def test_three_act_has_three_beats(self):
        """THREE_ACT should have 3 beat entries."""
        beats = STRUCTURE_BEATS[StoryStructure.THREE_ACT]
        assert len(beats) == 3

    def test_hero_journey_has_twelve_beats(self):
        """HERO_JOURNEY should have 12 stages."""
        beats = STRUCTURE_BEATS[StoryStructure.HERO_JOURNEY]
        assert len(beats) == 12

    def test_save_the_cat_has_fifteen_beats(self):
        """SAVE_THE_CAT should have 15 beats."""
        beats = STRUCTURE_BEATS[StoryStructure.SAVE_THE_CAT]
        assert len(beats) == 15

    def test_beat_ratios_sum_near_one(self):
        """Beat ratios in each structure should sum to approximately 1.0."""
        for structure, beats in STRUCTURE_BEATS.items():
            total = sum(beats.values())
            assert 0.95 <= total <= 1.05, f"{structure} ratios sum to {total}"

    def test_enum_values(self):
        """StoryStructure should have correct string values."""
        assert StoryStructure.THREE_ACT.value == "three_act"
        assert StoryStructure.HERO_JOURNEY.value == "hero_journey"
        assert StoryStructure.SAVE_THE_CAT.value == "save_the_cat"
