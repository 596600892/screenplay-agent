"""video_bridge.py — Bridge to MoneyPrinterTurbo for video scene generation.

视频桥接模块：将剧本场景转换为视频生成关键词与指令，
整合 MoneyPrinterTurbo 实现自动化视频制作。

This module converts screenplay scenes into video production assets:
visual keywords for stock footage search, composition suggestions,
camera directions, and full video script generation for MoneyPrinterTurbo.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .core import Scene, Screenplay, ScreenplayEngine


# ---------------------------------------------------------------------------
# Data Models
# 数据模型
# ---------------------------------------------------------------------------


@dataclass
class StoryboardScene:
    """A single scene translated into video production terms.

    转化为视频制作术语的单个场景。

    Attributes:
        scene_number: Original scene number / 原始场景编号
        heading: Slug line from the screenplay / 剧本场标
        visual_keywords: Keywords for stock footage search (Pexels, etc.) / 视频素材搜索关键词
        mood: Visual mood and lighting / 视觉氛围与灯光
        composition: Camera framing and motion suggestions / 构图与运镜建议
        transitions: Suggested transitions / 建议的转场
        audio_hints: Sound design cues / 音效设计提示
        duration_seconds: Estimated scene duration / 预估时长
    """

    scene_number: int = 1
    heading: str = ""
    visual_keywords: list[str] = field(default_factory=list)
    mood: str = "neutral"
    composition: str = "standard shot"
    transitions: str = "cut"
    audio_hints: str = ""
    duration_seconds: int = 30


@dataclass
class VideoScript:
    """A complete video production script consumable by MoneyPrinterTurbo.

    完整的视频制作脚本，可供 MoneyPrinterTurbo 使用。

    Attributes:
        title: Video title / 视频标题
        scenes: List of StoryboardScenes / 故事板场景列表
        total_duration: Estimated total duration / 预估总时长
        music_mood: Suggested background music style / 建议的背景音乐风格
        voiceover_style: Narration tone / 旁白风格
    """

    title: str = "Untitled Video"
    scenes: list[StoryboardScene] = field(default_factory=list)
    total_duration: int = 0
    music_mood: str = "cinematic"
    voiceover_style: str = "dramatic narration"

    def to_dict(self) -> dict[str, Any]:
        """Export as a serializable dictionary (compatible with MoneyPrinterTurbo).

        导出为可序列化的字典（兼容 MoneyPrinterTurbo）。"""
        return {
            "title": self.title,
            "total_duration_seconds": self.total_duration,
            "music_mood": self.music_mood,
            "voiceover_style": self.voiceover_style,
            "scenes": [asdict(s) for s in self.scenes],
        }

    def export(self, filepath: str) -> None:
        """Export the video script to a JSON file.

        将视频脚本导出为 JSON 文件。

        Args:
            filepath: Output file path / 输出文件路径
        """
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Visual Keyword Extraction
# 视觉关键词提取
# ---------------------------------------------------------------------------

# Location-to-visual mapping
# 地点到视觉元素的映射
_LOCATION_VISUALS: dict[str, list[str]] = {
    "apartment": ["modern apartment", "living room", "urban view from window", "cozy interior"],
    "house": ["suburban house", "front porch", "residential neighborhood", "family home"],
    "office": ["corporate office", "desk", "computer screens", "meeting room", "cubicles"],
    "street": ["city street", "pedestrians", "street lamps", "traffic", "neon signs"],
    "park": ["green park", "trees", "bench", "pathway", "sunlight through leaves"],
    "car": ["car interior", "driving", "road ahead", "dashboard", "rearview mirror"],
    "beach": ["ocean waves", "sandy beach", "sunset over water", "palm trees", "shoreline"],
    "forest": ["dense forest", "sunlight through trees", "mossy ground", "foggy woods"],
    "castle": ["stone castle", "battlements", "great hall", "stone walls", "tower"],
    "lab": ["scientific laboratory", "test tubes", "microscope", "high-tech equipment"],
    "hospital": ["hospital corridor", "operating room", "patient bed", "medical monitors"],
    "school": ["classroom", "desks", "blackboard", "hallway lockers", "school building"],
    "space": ["outer space", "stars", "spaceship", "nebula", "earth from orbit"],
    "underground": ["dark tunnel", "subway station", "underground bunker", "cave"],
    "rooftop": ["city skyline from rooftop", "sunset", "water tower", "aerial view"],
    "library": ["bookshelves", "reading room", "old books", "quiet study area"],
    "cafe": ["coffee shop", "espresso machine", "outdoor seating", "cozy cafe interior"],
    "restaurant": ["fine dining", "restaurant kitchen", "candlelit table", "busy kitchen"],
    "bar": ["dimly lit bar", "bartender", "neon sign", "whiskey glasses", "pool table"],
    "church": ["church interior", "stained glass", "pews", "altar", "candlelight"],
    "bridge": ["suspension bridge", "river view", "city bridge", "sunset on bridge"],
    "airport": ["airport terminal", "runway", "boarding gate", "airplane taking off"],
    "ship": ["cargo ship", "ocean view", "deck", "captain's bridge", "container ship"],
    "desert": ["sand dunes", "cactus", "desert highway", "scorching sun", "oasis"],
    "island": ["tropical island", "palm trees", "crystal water", "white sand beach"],
}

# Mood-to-visual mapping
# 氛围到视觉元素的映射
_MOOD_VISUALS: dict[str, list[str]] = {
    "dark": ["low key lighting", "shadows", "moody atmosphere", "dark tones"],
    "foreboding": ["ominous sky", "dark clouds", "mist", "gloomy lighting"],
    "hopeful": ["golden hour", "warm light", "sunrise", "bright colors"],
    "melancholic": ["blue hour", "rain", "fog", "desaturated colors", "lonely figure"],
    "somber": ["gray sky", "rainy window", "dim light", "monochrome palette"],
    "joyful": ["bright sunlight", "vivid colors", "laughing", "slow motion joy"],
    "tense": ["shallow depth of field", "close up faces", "dutch angle", "quick cuts"],
    "suspenseful": ["dark corners", "slow zoom", "shadows moving", "eerie silence"],
    "high-energy": ["fast camera movement", "bright contrast", "dynamic action", "steadycam"],
    "dynamic": ["handheld camera", "rapid cuts", "wide angle", "moving camera"],
    "warm": ["golden light", "candlelight", "warm color grade", "soft focus"],
    "intimate": ["close up", "soft lighting", "shallow depth of field", "warm tones"],
    "frightening": ["horror lighting", "extreme close up", "darkness", "shock cuts"],
    "ominous": ["shadowy figure", "low angle", "cold blue light", "creeping camera"],
    "mysterious": ["smoke", "silhouette", "foggy lens", "candle flicker"],
    "enigmatic": ["dreamlike", "soft focus", "reflections", "unusual angles"],
    "noir": ["high contrast", "venetian blinds shadows", "rain at night", "fedora silhouette"],
    "shadowy": ["chiaroscuro", "partial silhouette", "dark room", "single light source"],
}


class VideoBridge:
    """Bridge between screenplay scenes and video production.

    剧本场景与视频制作之间的桥接器。

    Converts screenplay Scenes into StoryboardScenes with visual keywords,
    composition suggestions, and full VideoScripts for MoneyPrinterTurbo.

    Attributes:
        engine: Optional ScreenplayEngine for context / 可选的剧本引擎上下文
        default_duration: Default scene duration in seconds / 默认场景时长（秒）
    """

    def __init__(
        self,
        engine: Any = None,
        default_duration: int = 30,
    ):
        """Initialize the video bridge.

        初始化视频桥接器。

        Args:
            engine: ScreenplayEngine instance (optional) / 剧本引擎实例（可选）
            default_duration: Default seconds per scene / 每场景默认秒数
        """
        self.engine = engine
        self.default_duration = default_duration

    # ------------------------------------------------------------------
    # Scene Translation
    # 场景翻译
    # ------------------------------------------------------------------

    def scene_to_storyboard(self, scene: Scene) -> StoryboardScene:
        """Convert a screenplay Scene to a StoryboardScene with visual keywords.

        将剧本场景转换为带有视觉关键词的故事板场景。

        Args:
            scene: A Scene from the screenplay / 剧本中的场景

        Returns:
            StoryboardScene with extracted visual keywords and composition notes
        """
        location_lower = scene.location.lower().strip()

        # Gather location visuals / 收集地点视觉元素
        keywords: list[str] = []
        for loc_key, visuals in _LOCATION_VISUALS.items():
            if loc_key in location_lower:
                keywords.extend(visuals)

        # Gather mood visuals / 收集氛围视觉元素
        mood_lower = scene.mood.lower()
        for mood_key, visuals in _MOOD_VISUALS.items():
            if mood_key in mood_lower:
                keywords.extend(visuals)

        # Extract action keywords / 提取动作关键词
        if scene.action:
            action_keywords = self._extract_action_keywords(scene.action)
            keywords.extend(action_keywords)

        # Time-of-day keywords / 时间关键词
        time_keywords = {
            "DAY": "daylight",
            "NIGHT": "nighttime",
            "DAWN": "dawn morning light",
            "DUSK": "dusk evening glow",
            "MORNING": "morning sunlight",
        }
        if scene.time_of_day in time_keywords:
            keywords.append(time_keywords[scene.time_of_day])

        # Deduplicate / 去重
        seen = set()
        unique_keywords: list[str] = []
        for kw in keywords:
            if kw.lower() not in seen:
                seen.add(kw.lower())
                unique_keywords.append(kw)

        # Determine composition based on mood / 根据氛围确定构图
        composition = self._suggest_composition(scene.mood)

        # Determine transitions / 确定转场
        transitions = self._suggest_transition(scene.mood)

        # Audio hints / 音效提示
        audio = self._suggest_audio(scene.mood, scene.location)

        return StoryboardScene(
            scene_number=scene.number,
            heading=scene.heading,
            visual_keywords=unique_keywords[:10],  # Limit to top 10 / 限制前10个
            mood=scene.mood or "neutral",
            composition=composition,
            transitions=transitions,
            audio_hints=audio,
            duration_seconds=self.default_duration,
        )

    # ------------------------------------------------------------------
    # Full Video Script Generation
    # 完整视频脚本生成
    # ------------------------------------------------------------------

    def to_video_script(
        self,
        screenplay: Any,
        music_mood: str = "cinematic",
        voiceover_style: str = "dramatic narration",
    ) -> VideoScript:
        """Convert an entire screenplay into a VideoScript for production.

        将整个剧本转换为可供制作使用的视频脚本。

        Args:
            screenplay: Screenplay object / 剧本对象
            music_mood: Background music mood / 背景音乐风格
            voiceover_style: Narration style / 旁白风格

        Returns:
            VideoScript with all scenes translated to storyboard format
        """
        storyboard_scenes = [
            self.scene_to_storyboard(scene) for scene in screenplay.scenes
        ]
        total_duration = sum(s.duration_seconds for s in storyboard_scenes)

        return VideoScript(
            title=screenplay.title,
            scenes=storyboard_scenes,
            total_duration=total_duration,
            music_mood=music_mood,
            voiceover_style=voiceover_style,
        )

    # ------------------------------------------------------------------
    # Individual Scene Analysis
    # 单场景分析
    # ------------------------------------------------------------------

    def search_keywords(self, scene: Scene) -> list[str]:
        """Extract optimal stock footage search keywords from a scene.

        从场景中提取最佳素材库搜索关键词（适用于 Pexels/Pixabay）。

        Args:
            scene: A screenplay Scene / 剧本场景

        Returns:
            List of search keyword strings / 搜索关键词列表
        """
        storyboard = self.scene_to_storyboard(scene)
        return storyboard.visual_keywords

    def composition_suggestions(self, scene: Scene) -> str:
        """Get camera composition suggestions for a scene.

        获取场景的镜头构图建议。

        Args:
            scene: A screenplay Scene / 剧本场景

        Returns:
            Composition description string / 构图描述字符串
        """
        return self._suggest_composition(scene.mood)

    # ------------------------------------------------------------------
    # Batch Processing
    # 批量处理
    # ------------------------------------------------------------------

    def from_screenplay_file(self, filepath: str) -> VideoScript:
        """Load a screenplay from a JSON file and convert to VideoScript.

        从 JSON 文件加载剧本并转换为视频脚本。

        Args:
            filepath: Path to the screenplay JSON file / 剧本 JSON 文件路径

        Returns:
            VideoScript ready for production
        """
        from .core import Screenplay

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        screenplay = Screenplay.from_dict(data)
        return self.to_video_script(screenplay)

    def export_to_moneypricnerturbo(
        self,
        video_script: VideoScript,
        output_path: str = "output_video_config.json",
    ) -> str:
        """Export a VideoScript to MoneyPrinterTurbo-compatible JSON.

        将视频脚本导出为 MoneyPrinterTurbo 兼容的 JSON 格式。

        Args:
            video_script: The VideoScript to export / 待导出的视频脚本
            output_path: Output file path / 输出文件路径

        Returns:
            Path to the exported JSON file / 导出的 JSON 文件路径
        """
        video_script.export(output_path)
        return output_path

    # ------------------------------------------------------------------
    # Internal Helpers
    # 内部辅助方法
    # ------------------------------------------------------------------

    def _extract_action_keywords(self, action: str) -> list[str]:
        """Extract visual keywords from action/description text.

        从动作/描述文本中提取视觉关键词。

        Args:
            action: The action block text / 动作描述文本

        Returns:
            List of extracted keywords
        """
        # Common visual action words / 常见视觉动作词
        action_cues = [
            "walk", "run", "drive", "fight", "explore", "search",
            "climb", "jump", "fall", "swim", "fly", "crawl",
            "stare", "whisper", "shout", "laugh", "cry", "smile",
            "rain", "snow", "fire", "explosion", "chase", "escape",
        ]
        found: list[str] = []
        text_lower = action.lower()
        for cue in action_cues:
            if cue in text_lower:
                found.append(cue)
        return found

    def _suggest_composition(self, mood: str) -> str:
        """Suggest camera composition based on scene mood.

        根据场景氛围建议镜头构图。"""
        mood_lower = mood.lower()
        if any(w in mood_lower for w in ["dark", "ominous", "frightening", "noir"]):
            return "Low-angle shots, chiaroscuro lighting, shallow depth of field, dutch angles"
        if any(w in mood_lower for w in ["joyful", "hopeful", "warm", "light"]):
            return "Wide-angle establishing shots, golden hour lighting, steady tracking shots"
        if any(w in mood_lower for w in ["tense", "suspenseful"]):
            return "Close-ups, handheld camera, slow zooms, crash zooms, POV shots"
        if any(w in mood_lower for w in ["dynamic", "high-energy", "action"]):
            return "Fast cuts, wide shots, steadicam tracking, aerial drone shots"
        if any(w in mood_lower for w in ["melancholic", "somber"]):
            return "Static camera, long takes, wide framing, slow pans, close-up details"
        if any(w in mood_lower for w in ["mysterious", "enigmatic"]):
            return "Shallow focus, reflections, silhouettes, canted angles, shadow play"
        return "Standard coverage: master shot, medium two-shot, close-ups"

    def _suggest_transition(self, mood: str) -> str:
        """Suggest video transitions based on scene mood.

        根据场景氛围建议视频转场。"""
        mood_lower = mood.lower()
        if any(w in mood_lower for w in ["tense", "action", "dynamic", "high-energy"]):
            return "quick cut, smash cut"
        if any(w in mood_lower for w in ["dark", "ominous", "frightening", "noir"]):
            return "dissolve to black, slow fade"
        if any(w in mood_lower for w in ["joyful", "hopeful", "warm"]):
            return "cross dissolve, fade in"
        if any(w in mood_lower for w in ["melancholic", "somber"]):
            return "slow dissolve, fade to black"
        if any(w in mood_lower for w in ["mysterious", "enigmatic"]):
            return "match cut, iris in, dissolve"
        return "standard cut"

    def _suggest_audio(self, mood: str, location: str) -> str:
        """Suggest audio/sound design cues based on mood and location.

        根据氛围和地点建议音效设计。"""
        hints: list[str] = []
        location_lower = location.lower()
        mood_lower = mood.lower()

        # Location-based sounds / 基于地点的声音
        location_sounds = {
            "street": "traffic hum, footsteps, distant sirens",
            "beach": "ocean waves, seagulls, wind",
            "forest": "birds chirping, leaves rustling, wind through trees",
            "rain": "rainfall, thunder, dripping water",
            "car": "engine hum, road noise, radio static",
            "cafe": "coffee machine, soft chatter, clinking cups",
            "bar": "murmur of voices, clinking glasses, background music",
            "church": "organ music, echoing footsteps, whispered prayers",
            "hospital": "beeping monitors, hushed voices, intercom announcements",
        }
        for kw, sound in location_sounds.items():
            if kw in location_lower:
                hints.append(sound)

        # Mood-based sounds / 基于氛围的声音
        mood_sounds = {
            "dark": "deep drone, low ambient tone",
            "tense": "heartbeat pulse, rising strings",
            "joyful": "light piano, birdsong, warm ambient",
            "sad": "melancholic piano, solo cello",
            "action": "percussive hits, intense orchestral stabs",
            "noir": "saxophone, jazz, distant rain",
            "scary": "creaking door, wind howl, eerie silence",
            "mysterious": "ethereal pads, glockenspiel, reversed sounds",
        }
        for kw, sound in mood_sounds.items():
            if kw in mood_lower:
                hints.append(sound)

        if not hints:
            hints.append("ambient room tone")

        return "; ".join(hints)
