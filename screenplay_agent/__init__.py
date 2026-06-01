"""screenplay_agent — AI-powered screenplay writing and storyboard generation.

智能剧本写作与故事板生成引擎。

Exports:
    ScreenplayEngine — Core screenplay generation and formatting engine
    VideoBridge — Bridge to MoneyPrinterTurbo for video scene generation
    Scene, Character, Dialogue, Screenplay — Data models for screenplay components
"""

from .core import ScreenplayEngine, Scene, Character, Dialogue, Screenplay, StoryStructure
from .video_bridge import VideoBridge, StoryboardScene, VideoScript

__version__ = "0.1.0"
__all__ = [
    "ScreenplayEngine",
    "VideoBridge",
    "Scene",
    "Character",
    "Dialogue",
    "Screenplay",
    "StoryStructure",
    "StoryboardScene",
    "VideoScript",
]
