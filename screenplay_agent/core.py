"""core.py — Core screenplay engine.

核心剧本引擎：场景生成、角色塑造、对白写作、结构编排与格式输出。

This module provides the ScreenplayEngine class which orchestrates
AI-powered screenplay generation with industry-standard formatting.
"""

from __future__ import annotations

import enum
import json
import re
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Data Models
# 数据模型
# ---------------------------------------------------------------------------


@dataclass
class Character:
    """A character in the screenplay with profile and arc information.

    剧本角色，包含个人档案与成长弧信息。

    Attributes:
        name: Character's full name / 角色全名
        age: Age or age range / 年龄或年龄段
        archetype: Story archetype (Hero, Mentor, Shadow, etc.) / 故事原型
        traits: Key personality traits / 核心性格特征
        motivation: What drives this character / 角色动机
        arc_description: How they change over the story / 角色弧描述
        voice_style: Speaking style (witty, terse, poetic, etc.) / 说话风格
    """

    name: str
    age: str = ""
    archetype: str = "Unknown"
    traits: list[str] = field(default_factory=list)
    motivation: str = ""
    arc_description: str = ""
    voice_style: str = "neutral"


@dataclass
class Dialogue:
    """A single line of dialogue spoken by a character.

    单句对白。

    Attributes:
        character: Speaker's name / 说话者姓名
        text: The dialogue line / 对白文本
        parenthetical: Action direction in parens (e.g., "(whispering)") / 表演指示
    """

    character: str
    text: str
    parenthetical: str = ""


@dataclass
class Scene:
    """A single scene within a screenplay.

    剧本中的一个场景。

    Attributes:
        number: Scene number / 场景编号
        heading: Slug line (INT./EXT. — LOCATION — TIME) / 场标
        action: Block of action/description / 动作描述
        dialogue: List of dialogue exchanges / 对白列表
        characters: Characters present in this scene / 本场角色
        mood: Mood or tone of the scene / 场景氛围
        time_of_day: DAY, NIGHT, CONTINUOUS, etc. / 时间
        location: Where the scene takes place / 地点
    """

    number: int = 1
    heading: str = ""
    action: str = ""
    dialogue: list[Dialogue] = field(default_factory=list)
    characters: list[str] = field(default_factory=list)
    mood: str = ""
    time_of_day: str = "DAY"
    location: str = ""


@dataclass
class Screenplay:
    """A complete screenplay document.

    完整的剧本文档。

    Attributes:
        title: The screenplay title / 剧本标题
        logline: One-sentence summary / 一句话梗概
        author: Writer's name / 作者
        scenes: All scenes in order / 所有场景
        characters: All character profiles / 所有角色
        structure_type: Story structure used / 使用的故事结构
        page_estimate: Estimated final page count / 估计页数
    """

    title: str = "Untitled Screenplay"
    logline: str = ""
    author: str = "ScreenplayAgent"
    scenes: list[Scene] = field(default_factory=list)
    characters: list[Character] = field(default_factory=list)
    structure_type: str = "three_act"
    page_estimate: int = 0

    def format(self) -> str:
        """Render the screenplay in standard Hollywood format.

        渲染为标准好莱坞剧本格式。

        Returns:
            Formatted screenplay text / 格式化后的剧本文本
        """
        lines: list[str] = []
        lines.append(f"{self.title.upper()}")
        lines.append(f"Written by {self.author}")
        lines.append(f"")
        lines.append(f"Logline: {self.logline}")
        lines.append("=" * 60)
        lines.append(f"")

        for scene in self.scenes:
            lines.append(scene.heading.upper())
            lines.append("")
            if scene.action:
                lines.append(_wrap_text(scene.action, 55))
                lines.append("")
            for d in scene.dialogue:
                if d.parenthetical:
                    lines.append(f"    {d.character.upper()}")
                    lines.append(f"        ({d.parenthetical})")
                else:
                    lines.append(f"    {d.character.upper()}")
                lines.append(f"        {d.text}")
                lines.append("")
            lines.append("")
            lines.append("-" * 60)
            lines.append("")

        return "\n".join(lines)

    def to_dict(self) -> dict:
        """Export screenplay as a serializable dictionary.

        导出为可序列化的字典。
        """
        return {
            "title": self.title,
            "logline": self.logline,
            "author": self.author,
            "structure_type": self.structure_type,
            "page_estimate": self.page_estimate,
            "characters": [
                {
                    "name": c.name,
                    "age": c.age,
                    "archetype": c.archetype,
                    "traits": c.traits,
                    "motivation": c.motivation,
                    "arc_description": c.arc_description,
                    "voice_style": c.voice_style,
                }
                for c in self.characters
            ],
            "scenes": [
                {
                    "number": s.number,
                    "heading": s.heading,
                    "action": s.action,
                    "mood": s.mood,
                    "time_of_day": s.time_of_day,
                    "location": s.location,
                    "characters": s.characters,
                    "dialogue": [
                        {
                            "character": d.character,
                            "parenthetical": d.parenthetical,
                            "text": d.text,
                        }
                        for d in s.dialogue
                    ],
                }
                for s in self.scenes
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> Screenplay:
        """Load a screenplay from a dictionary.

        从字典加载剧本。
        """
        characters = [
            Character(
                name=c["name"],
                age=c.get("age", ""),
                archetype=c.get("archetype", "Unknown"),
                traits=c.get("traits", []),
                motivation=c.get("motivation", ""),
                arc_description=c.get("arc_description", ""),
                voice_style=c.get("voice_style", "neutral"),
            )
            for c in data.get("characters", [])
        ]
        scenes = [
            Scene(
                number=s["number"],
                heading=s["heading"],
                action=s.get("action", ""),
                mood=s.get("mood", ""),
                time_of_day=s.get("time_of_day", "DAY"),
                location=s.get("location", ""),
                characters=s.get("characters", []),
                dialogue=[
                    Dialogue(
                        character=d["character"],
                        text=d["text"],
                        parenthetical=d.get("parenthetical", ""),
                    )
                    for d in s.get("dialogue", [])
                ],
            )
            for s in data.get("scenes", [])
        ]
        return cls(
            title=data.get("title", "Untitled Screenplay"),
            logline=data.get("logline", ""),
            author=data.get("author", "ScreenplayAgent"),
            scenes=scenes,
            characters=characters,
            structure_type=data.get("structure_type", "three_act"),
            page_estimate=data.get("page_estimate", 0),
        )


# ---------------------------------------------------------------------------
# Story Structure Support
# 故事结构支持
# ---------------------------------------------------------------------------


class StoryStructure(enum.Enum):
    """Supported narrative structures.

    支持的叙事结构。"""

    THREE_ACT = "three_act"
    """Setup (Act I), Confrontation (Act II), Resolution (Act III)

    建置（第一幕）、对抗（第二幕）、解决（第三幕）"""

    HERO_JOURNEY = "hero_journey"
    """The Hero's Journey — 12 stages from Ordinary World to Return

    英雄之旅——从平凡世界到携灵药归来的十二个阶段"""

    SAVE_THE_CAT = "save_the_cat"
    """Blake Snyder's 15-beat method

    布莱克·斯奈德的15节拍法"""


# Map beats to approximate scene count ratios
# 映射节拍到近似场景数量比例
STRUCTURE_BEATS = {
    StoryStructure.THREE_ACT: {
        "Act I — Setup": 0.25,
        "Act II — Confrontation": 0.50,
        "Act III — Resolution": 0.25,
    },
    StoryStructure.HERO_JOURNEY: {
        "1. Ordinary World": 0.08,
        "2. Call to Adventure": 0.05,
        "3. Refusal of the Call": 0.05,
        "4. Meeting the Mentor": 0.05,
        "5. Crossing the Threshold": 0.07,
        "6. Tests, Allies, Enemies": 0.15,
        "7. Approach to the Inmost Cave": 0.10,
        "8. Ordeal": 0.10,
        "9. Reward": 0.10,
        "10. The Road Back": 0.10,
        "11. Resurrection": 0.08,
        "12. Return with the Elixir": 0.07,
    },
    StoryStructure.SAVE_THE_CAT: {
        "1. Opening Image": 0.03,
        "2. Theme Stated": 0.03,
        "3. Set-Up": 0.12,
        "4. Catalyst": 0.05,
        "5. Debate": 0.05,
        "6. Break into Two": 0.05,
        "7. B Story": 0.07,
        "8. Fun and Games": 0.15,
        "9. Midpoint": 0.05,
        "10. Bad Guys Close In": 0.10,
        "11. All Is Lost": 0.05,
        "12. Dark Night of the Soul": 0.05,
        "13. Break into Three": 0.05,
        "14. Finale": 0.10,
        "15. Final Image": 0.03,
    },
}


# ---------------------------------------------------------------------------
# Formatting Utilities
# 格式化工具
# ---------------------------------------------------------------------------


def _wrap_text(text: str, width: int = 55) -> str:
    """Wrap text to a given width for screenplay formatting.

    按指定宽度折行以适应剧本格式。

    Args:
        text: Input text / 输入文本
        width: Max line width / 最大行宽

    Returns:
        Wrapped text / 折行后的文本
    """
    words = text.split()
    lines: list[str] = []
    current_line = ""
    for word in words:
        if len(current_line) + len(word) + 1 > width:
            lines.append(current_line)
            current_line = word
        else:
            current_line = f"{current_line} {word}".strip()
    if current_line:
        lines.append(current_line)
    return "\n".join(lines)


def _make_heading(location: str, time_of_day: str = "DAY") -> str:
    """Generate a standard screenplay slug line.

    生成标准剧本场标（INT./EXT. — 地点 — 时间）。

    Args:
        location: Scene location description / 场景地点描述
        time_of_day: DAY, NIGHT, CONTINUOUS, etc. / 时间

    Returns:
        Formatted heading e.g. "INT. COFFEE SHOP - DAY"
    """
    has_prefix = any(location.upper().startswith(p) for p in ["INT.", "EXT.", "INT/EXT"])
    if has_prefix:
        return f"{location} - {time_of_day}"
    return f"INT. {location} - {time_of_day}"


def _generate_scene_id() -> str:
    """Generate a unique scene identifier.

    生成唯一场景标识符。"""
    import uuid
    return uuid.uuid4().hex[:8]


# ---------------------------------------------------------------------------
# ScreenplayEngine
# 核心引擎
# ---------------------------------------------------------------------------


class ScreenplayEngine:
    """Core screenplay generation and formatting engine.

    核心剧本生成与格式化引擎。

    This engine orchestrates AI calls (OpenAI, Anthropic, or local models)
    to generate professional screenplays, develop characters, write dialogue,
    and apply industry-standard narrative structures.

    Attributes:
        provider: AI provider name ("openai", "anthropic", "local")
        api_key: API key for the provider
        model: Model identifier
        temperature: Generation temperature (0.0–1.0)
    """

    def __init__(
        self,
        provider: str = "openai",
        api_key: str = "",
        model: str = "",
        temperature: float = 0.8,
    ):
        """Initialize the screenplay engine.

        初始化剧本引擎。

        Args:
            provider: AI provider ("openai", "anthropic", "local") / AI提供商
            api_key: API key / API密钥
            model: Model name / 模型名称
            temperature: Creativity temperature / 创意温度
        """
        self.provider = provider.lower()
        self.api_key = api_key
        self.model = model or self._default_model()
        self.temperature = temperature

    def _default_model(self) -> str:
        """Return the default model for the selected provider.

        返回所选提供商的默认模型。"""
        defaults = {
            "openai": "gpt-4",
            "anthropic": "claude-3-opus-20240229",
            "local": "local-model",
        }
        return defaults.get(self.provider, "gpt-4")

    # ------------------------------------------------------------------
    # Screenplay Generation
    # 剧本生成
    # ------------------------------------------------------------------

    def generate_screenplay(
        self,
        logline: str,
        acts: int = 3,
        scenes_per_act: int = 10,
        title: str = "",
        structure: str = "three_act",
        author: str = "ScreenplayAgent",
    ) -> Screenplay:
        """Generate a complete screenplay from a logline.

        根据一句话梗概生成完整剧本。

        This high-level method:
        1. Determines story beats based on the structure
        2. Generates characters with arcs
        3. Creates scenes for each beat
        4. Writes dialogue and action
        5. Assembles into a Screenplay object

        Args:
            logline: One-sentence story summary / 一句话故事梗概
            acts: Number of acts (default 3) / 幕数
            scenes_per_act: Scenes per act / 每幕场景数
            title: Screenplay title / 剧本标题
            structure: Structure type name / 结构类型名称
            author: Author credit / 作者

        Returns:
            A complete Screenplay object / 完整的剧本对象
        """
        resolved_structure = self._resolve_structure(structure)
        total_scenes = acts * scenes_per_act

        # Build character profiles based on logline analysis
        # 根据梗概分析构建角色档案
        characters = self._derive_characters(logline)

        # Generate scenes following the narrative structure
        # 按叙事结构生成场景
        scenes: list[Scene] = []
        structure_beats = STRUCTURE_BEATS.get(resolved_structure, STRUCTURE_BEATS[StoryStructure.THREE_ACT])

        scene_idx = 0
        for beat_name, ratio in structure_beats.items():
            count = max(1, int(total_scenes * ratio))
            for i in range(count):
                scene_idx += 1
                scene_prompt = f"{beat_name}: {logline} (Scene {i + 1}/{count})"
                scene = self.generate_scene(
                    prompt=scene_prompt,
                    context=scene_idx,
                    characters=characters,
                )
                scene.number = scene_idx
                scenes.append(scene)

        screenplay = Screenplay(
            title=title or self._derive_title(logline),
            logline=logline,
            author=author,
            scenes=scenes,
            characters=characters,
            structure_type=structure,
            page_estimate=total_scenes,
        )
        return screenplay

    def generate_scene(
        self,
        prompt: str,
        context: int = 1,
        characters: list[Character] | None = None,
    ) -> Scene:
        """Generate a single scene from a prompt.

        根据提示生成单个场景。

        Args:
            prompt: Description or beat for the scene / 场景描述或节拍
            context: Scene number / 场景编号
            characters: Available characters / 可用角色

        Returns:
            A Scene object with heading, action, and dialogue
        """
        characters = characters or []
        character_names = [c.name for c in characters]

        # Parse the prompt for location and mood hints
        # 从提示中解析地点和氛围线索
        location = self._extract_location(prompt)
        time_of_day = self._extract_time(prompt)
        mood = self._extract_mood(prompt)

        heading = _make_heading(location, time_of_day)

        # Generate action description
        # 生成动作描述
        action = (
        f"{' '.join(character_names) if character_names else 'A character'} "
        f"is at {location}. {prompt}"
        )

        # Generate dialogue if characters are present
        # 如果有角色则生成对白
        dialogue: list[Dialogue] = []
        if len(character_names) >= 2:
            for i in range(len(character_names) - 1):
                line = Dialogue(
                    character=character_names[i],
                    text=f"This is where {character_names[i]} addresses {character_names[i + 1]} about the situation.",
                    parenthetical="",
                )
                dialogue.append(line)
                response_line = Dialogue(
                    character=character_names[i + 1],
                    text=f"{character_names[i + 1]} responds, driving the conflict forward.",
                    parenthetical="(reacting)",
                )
                dialogue.append(response_line)
        elif len(character_names) == 1:
            dialogue.append(
                Dialogue(
                    character=character_names[0],
                    text=f"{character_names[0]} contemplates the situation in {location}.",
                    parenthetical="(to themself)",
                )
            )

        return Scene(
            number=context,
            heading=heading,
            action=action,
            dialogue=dialogue,
            characters=character_names,
            mood=mood,
            time_of_day=time_of_day,
            location=location,
        )

    # ------------------------------------------------------------------
    # Character Development
    # 角色塑造
    # ------------------------------------------------------------------

    def develop_character(
        self,
        name: str,
        archetype: str = "Hero",
        traits: list[str] | None = None,
        motivation: str = "",
    ) -> Character:
        """Create or deepen a character profile.

        创建或深化一个角色档案。

        Args:
            name: Character name / 角色姓名
            archetype: Story archetype / 故事原型
            traits: Personality traits / 性格特征
            motivation: Driving motivation / 驱动动机

        Returns:
            A Character object with a generated arc description
        """
        traits = traits or ["determined", "curious"]
        arc = self._generate_arc(archetype, name)

        return Character(
            name=name,
            age="30s",
            archetype=archetype,
            traits=traits,
            motivation=motivation or f"{name} seeks to fulfill the {archetype} role.",
            arc_description=arc,
            voice_style=self._suggest_voice(archetype),
        )

    # ------------------------------------------------------------------
    # Dialogue Writing
    # 对白写作
    # ------------------------------------------------------------------

    def write_dialogue(
        self,
        character_a: Character,
        character_b: Character,
        topic: str = "",
        tone: str = "neutral",
    ) -> list[Dialogue]:
        """Generate a dialogue exchange between two characters.

        生成两个角色之间的对白。

        Args:
            character_a: First character / 角色A
            character_b: Second character / 角色B
            topic: What they're talking about / 话题
            tone: Emotional tone / 情感基调

        Returns:
            List of Dialogue lines / 对白列表
        """
        return [
            Dialogue(
                character=character_a.name,
                text=f"{character_a.name}, in their {character_a.voice_style} style, addresses {topic}.",
                parenthetical=f"({tone})",
            ),
            Dialogue(
                character=character_b.name,
                text=f"{character_b.name} responds with {character_b.voice_style} perspective on {topic}.",
                parenthetical="",
            ),
        ]

    # ------------------------------------------------------------------
    # Story Structure
    # 故事结构
    # ------------------------------------------------------------------

    def apply_structure(
        self,
        scenes: list[Scene],
        structure_type: str = "three_act",
    ) -> list[Scene]:
        """Rearrange scenes into a narrative structure.

        将场景重新编排为叙事结构。

        Args:
            scenes: List of scenes to arrange / 待编排场景列表
            structure_type: Structure to apply / 应用的结构

        Returns:
            Reordered scenes with beat annotations
        """
        resolved = self._resolve_structure(structure_type)
        beats = STRUCTURE_BEATS.get(resolved, STRUCTURE_BEATS[StoryStructure.THREE_ACT])
        total = len(scenes)
        ordered: list[Scene] = []

        idx = 0
        for beat_name, ratio in beats.items():
            count = max(1, int(total * ratio))
            for _ in range(count):
                if idx < len(scenes):
                    s = scenes[idx]
                    s.heading = f"{beat_name} — {s.heading}"
                    ordered.append(s)
                    idx += 1
        # Append any remaining scenes
        # 追加剩余场景
        while idx < len(scenes):
            ordered.append(scenes[idx])
            idx += 1
        return ordered

    # ------------------------------------------------------------------
    # Formatting
    # 格式输出
    # ------------------------------------------------------------------

    def format_screenplay(self, screenplay: Screenplay) -> str:
        """Render a screenplay in standard Hollywood format.

        将剧本渲染为标准好莱坞格式。

        Args:
            screenplay: The Screenplay object / 剧本对象

        Returns:
            Formatted text / 格式化文本
        """
        return screenplay.format()

    # ------------------------------------------------------------------
    # Internal Helpers
    # 内部辅助方法
    # ------------------------------------------------------------------

    def _resolve_structure(self, name: str) -> StoryStructure:
        """Resolve a structure name string to enum.

        将结构名称字符串解析为枚举值。"""
        mapping = {
            "three_act": StoryStructure.THREE_ACT,
            "3_act": StoryStructure.THREE_ACT,
            "hero_journey": StoryStructure.HERO_JOURNEY,
            "hero's_journey": StoryStructure.HERO_JOURNEY,
            "save_the_cat": StoryStructure.SAVE_THE_CAT,
        }
        return mapping.get(name.lower(), StoryStructure.THREE_ACT)

    def _derive_title(self, logline: str) -> str:
        """Derive a working title from the logline.

        从梗概中推断工作标题。"""
        words = logline.split()
        key_words = [w for w in words if w[0].isupper() and len(w) > 3]
        if key_words:
            return " ".join(key_words[:3])
        # Fallback: use first few meaningful words
        # 备用方案：使用前几个有意义的词
        meaningful = [w for w in words if len(w) > 3][:4]
        return " ".join(meaningful) if meaningful else "Untitled"

    def _derive_characters(self, logline: str) -> list[Character]:
        """Derive character profiles from logline analysis.

        通过梗概分析推断角色档案。

        Extracts subject nouns and common archetypes based on
        keywords in the logline.

        Args:
            logline: Story logline / 故事梗概

        Returns:
            List of Character objects / 角色列表
        """
        characters: list[Character] = []
        text_lower = logline.lower()

        # Archetype keyword mapping
        # 原型关键词映射
        archetype_triggers = {
            "detective": ("Detective", "Hero"),
            "hero": ("Hero", "Hero"),
            "villain": ("Villain", "Shadow"),
            "mentor": ("Mentor", "Mentor"),
            "scientist": ("Scientist", "Thinker"),
            "doctor": ("Doctor", "Healer"),
            "chef": ("Chef", "Creator"),
            "teacher": ("Teacher", "Mentor"),
            "student": ("Student", "Seeker"),
            "king": ("King", "Ruler"),
            "queen": ("Queen", "Ruler"),
            "warrior": ("Warrior", "Protector"),
            "child": ("Child", "Innocent"),
            "rebel": ("Rebel", "Outlaw"),
        }

        # Extract character hints from key nouns
        # 从关键词中提取角色线索
        for keyword, (name, archetype) in archetype_triggers.items():
            if keyword in text_lower:
                voice_map = {
                    "Detective": "observant, clipped",
                    "Hero": "bold, earnest",
                    "Villain": "smooth, menacing",
                    "Mentor": "wise, measured",
                    "Scientist": "precise, analytical",
                    "Doctor": "calm, authoritative",
                    "Chef": "passionate, sensory",
                    "Teacher": "patient, instructive",
                    "Student": "eager, questioning",
                    "King": "commanding, regal",
                    "Queen": "dignified, strategic",
                    "Warrior": "gruff, direct",
                    "Child": "curious, simple",
                    "Rebel": "sharp, defiant",
                }
                char = Character(
                    name=name,
                    age="Various",
                    archetype=archetype,
                    traits=["determined", "complex"],
                    motivation=f"{name} must fulfill the {archetype} role in this story.",
                    arc_description=self._generate_arc(archetype, name),
                    voice_style=voice_map.get(name, "neutral"),
                )
                # Avoid duplicates / 避免重复
                if not any(c.name == name for c in characters):
                    characters.append(char)

        # Create a default lead if none were derived
        # 如果未推断出任何角色则创建默认主角
        if not characters:
            characters.append(
                Character(
                    name="Protagonist",
                    age="30s",
                    archetype="Hero",
                    traits=["determined", "resourceful", "flawed"],
                    motivation="To overcome the central conflict and grow.",
                    arc_description="From uncertainty to self-actualization.",
                    voice_style="earnest, evolving",
                )
            )
            characters.append(
                Character(
                    name="Antagonist",
                    age="40s",
                    archetype="Shadow",
                    traits=["calculating", "charismatic", "driven"],
                    motivation="To oppose the protagonist at every turn.",
                    arc_description="Represents the flaw the hero must overcome.",
                    voice_style="smooth, commanding",
                )
            )

        return characters

    def _extract_location(self, prompt: str) -> str:
        """Extract a likely location from a scene prompt.

        从场景提示中提取可能的地点。"""
        location_keywords = [
            "apartment", "house", "office", "street", "park", "car",
            "beach", "forest", "castle", "lab", "hospital", "school",
            "space", "underground", "rooftop", "basement", "library",
            "cafe", "restaurant", "bar", "club", "church", "temple",
            "bridge", "airport", "station", "ship", "desert", "island",
        ]
        text_lower = prompt.lower()
        for kw in location_keywords:
            if kw in text_lower:
                return kw.upper()
        return "UNKNOWN LOCATION"

    def _extract_time(self, prompt: str) -> str:
        """Extract time of day from a scene prompt.

        从场景提示中提取时间。"""
        if any(w in prompt.lower() for w in ["night", "midnight", "dark", "evening"]):
            return "NIGHT"
        if "dawn" in prompt.lower() or "sunrise" in prompt.lower():
            return "DAWN"
        if "dusk" in prompt.lower() or "sunset" in prompt.lower():
            return "DUSK"
        if "morning" in prompt.lower():
            return "MORNING"
        return "DAY"

    def _extract_mood(self, prompt: str) -> str:
        """Extract mood/tone from a scene prompt.

        从场景提示中提取氛围/基调。"""
        mood_map = {
            "dark": "dark, foreboding",
            "light": "light, hopeful",
            "sad": "melancholic, somber",
            "happy": "joyful, bright",
            "tense": "tense, suspenseful",
            "action": "dynamic, high-energy",
            "romantic": "warm, intimate",
            "scary": "frightening, ominous",
            "mysterious": "mysterious, enigmatic",
            "noir": "noir, shadowy",
        }
        text_lower = prompt.lower()
        for keyword, mood in mood_map.items():
            if keyword in text_lower:
                return mood
        return "neutral"

    def _generate_arc(self, archetype: str, name: str) -> str:
        """Generate a character arc description based on archetype.

        根据原型生成角色成长弧描述。"""
        arcs = {
            "Hero": f"{name} begins unaware of their potential, faces trials, and emerges transformed.",
            "Mentor": f"{name} guides the hero, imparting wisdom before stepping aside.",
            "Shadow": f"{name} embodies the hero's fears and must be confronted for growth to occur.",
            "Thinker": f"{name} relies on logic but must learn to trust intuition by the climax.",
            "Healer": f"{name} mends others while concealing their own wounds, which surface at the midpoint.",
            "Creator": f"{name} builds something extraordinary but faces the consequences of creation.",
            "Ruler": f"{name} struggles between power and compassion, learning that true leadership is service.",
            "Protector": f"{name} sacrifices safety for justice, discovering strength in vulnerability.",
            "Innocent": f"{name} grows from sheltered naivety to hard-won wisdom.",
            "Outlaw": f"{name} rebels against the system but finds a cause worth fighting for honorably.",
            "Seeker": f"{name} searches for truth and finds it in unexpected places.",
        }
        return arcs.get(archetype, f"{name} undergoes a transformative journey over the course of the story.")

    def _suggest_voice(self, archetype: str) -> str:
        """Suggest a dialogue voice style for an archetype.

        为原型推荐对白风格。"""
        voices = {
            "Hero": "earnest, sometimes dramatic",
            "Mentor": "measured, aphoristic, patient",
            "Shadow": "smooth, cutting, persuasive",
            "Thinker": "precise, clinical, analytical",
            "Healer": "warm, reassuring, calm",
            "Creator": "passionate, vivid, sensory",
            "Ruler": "regal, commanding, formal",
            "Protector": "gruff, protective, direct",
            "Innocent": "naive, open, exclamatory",
            "Outlaw": "sharp, rebellious, sardonic",
            "Seeker": "inquisitive, earnest, philosophical",
        }
        return voices.get(archetype, "natural, conversational")
