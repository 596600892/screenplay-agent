#!/usr/bin/env python3
"""generate_screenplay.py — Example script demonstrating ScreenplayAgent usage.

示例脚本：演示如何使用 ScreenplayAgent 生成剧本并桥接到视频制作。

Usage:
    python generate_screenplay.py --logline "A chef discovers time-travel through food memories" --acts 3

This example shows the full pipeline:
1. Initialize the ScreenplayEngine
2. Generate characters
3. Build a screenplay scene by scene
4. Export to standard screenplay format
5. Convert to video storyboard via VideoBridge
"""

import argparse
import json
import sys
import os

# Add parent to path so we can run as script
# 将父目录加入路径以便作为脚本运行
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from screenplay_agent import ScreenplayEngine, VideoBridge


def main():
    """Run the screenplay generation example."""
    parser = argparse.ArgumentParser(
        description="Generate a screenplay using ScreenplayAgent"
    )
    parser.add_argument(
        "--logline",
        type=str,
        default="A washed-up jazz pianist finds a mysterious melody that can alter memories.",
        help="One-sentence story concept (logline)",
    )
    parser.add_argument(
        "--acts", type=int, default=3, help="Number of acts (default: 3)"
    )
    parser.add_argument(
        "--scenes-per-act",
        type=int,
        default=5,
        help="Scenes per act (default: 5)",
    )
    parser.add_argument(
        "--title",
        type=str,
        default="",
        help="Screenplay title (auto-derived if empty)",
    )
    parser.add_argument(
        "--structure",
        type=str,
        default="three_act",
        choices=["three_act", "hero_journey", "save_the_cat"],
        help="Narrative structure to use (default: three_act)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="",
        help="Output directory for generated files (default: current dir)",
    )
    parser.add_argument(
        "--video-export",
        action="store_true",
        default=True,
        help="Export video script for MoneyPrinterTurbo (default: True)",
    )

    args = parser.parse_args()

    # ------------------------------------------------------------------
    # Step 1: Initialize the engine
    # 第一步：初始化引擎
    # ------------------------------------------------------------------
    print("=" * 60)
    print("ScreenplayAgent — AI Screenplay Generator")
    print("=" * 60)
    print(f"\nLogline: {args.logline}")
    print(f"Structure: {args.structure}")
    print(f"Acts: {args.acts}, Scenes per act: {args.scenes_per_act}")
    print("-" * 60)

    engine = ScreenplayEngine(
        provider="openai",
        api_key=os.environ.get("OPENAI_API_KEY", ""),
        temperature=0.8,
    )

    # ------------------------------------------------------------------
    # Step 2: Derive characters from the logline
    # 第二步：从梗概推断角色
    # ------------------------------------------------------------------
    print("\n[1/4] Developing characters from logline...")
    characters = engine._derive_characters(args.logline)
    for c in characters:
        print(f"  - {c.name} ({c.archetype}): {', '.join(c.traits)}")
        print(f"    Voice: {c.voice_style}")
        print(f"    Arc: {c.arc_description}")

    # ------------------------------------------------------------------
    # Step 3: Generate the full screenplay
    # 第三步：生成完整剧本
    # ------------------------------------------------------------------
    print(f"\n[2/4] Generating screenplay ({args.acts} acts)...")
    screenplay = engine.generate_screenplay(
        logline=args.logline,
        acts=args.acts,
        scenes_per_act=args.scenes_per_act,
        title=args.title,
        structure=args.structure,
    )
    print(f"  Title: {screenplay.title}")
    print(f"  Scenes generated: {len(screenplay.scenes)}")
    print(f"  Characters: {len(screenplay.characters)}")

    # ------------------------------------------------------------------
    # Step 4: Format and save the screenplay
    # 第四步：格式化并保存剧本
    # ------------------------------------------------------------------
    print(f"\n[3/4] Formatting screenplay...")
    formatted = engine.format_screenplay(screenplay)

    output_dir = args.output or os.getcwd()
    os.makedirs(output_dir, exist_ok=True)

    # Save formatted screenplay text
    # 保存格式化剧本文本
    screenplay_path = os.path.join(output_dir, f"{screenplay.title.replace(' ', '_')}.txt")
    with open(screenplay_path, "w", encoding="utf-8") as f:
        f.write(formatted)
    print(f"  Screenplay saved to: {screenplay_path}")

    # Save screenplay as JSON for programmatic use
    # 保存为 JSON 以便程序化使用
    json_path = screenplay_path.replace(".txt", ".json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(screenplay.to_dict(), f, indent=2, ensure_ascii=False)
    print(f"  JSON export saved to: {json_path}")

    # Print a preview
    # 打印预览
    print("\n--- Screenplay Preview (first 3 scenes) ---")
    for scene in screenplay.scenes[:3]:
        print(f"\n{scene.heading}")
        if scene.action:
            print(f"  {scene.action[:120]}...")
        for d in scene.dialogue[:2]:
            parenthetical = f" ({d.parenthetical})" if d.parenthetical else ""
            print(f"  {d.character.upper()}{parenthetical}")
            print(f"      {d.text[:80]}...")
        print()

    # ------------------------------------------------------------------
    # Step 5: Bridge to video production
    # 第五步：桥接到视频制作
    # ------------------------------------------------------------------
    if args.video_export:
        print(f"\n[4/4] Converting to video storyboard...")
        bridge = VideoBridge(engine=engine, default_duration=25)

        # Convert first 3 scenes to storyboard for preview
        # 转换前3个场景为故事板预览
        for scene in screenplay.scenes[:3]:
            storyboard = bridge.scene_to_storyboard(scene)
            print(f"\n  Scene {storyboard.scene_number}: {storyboard.heading}")
            print(f"    Keywords: {', '.join(storyboard.visual_keywords[:5])}")
            print(f"    Composition: {storyboard.composition[:80]}...")
            print(f"    Audio: {storyboard.audio_hints[:80]}...")

        # Generate full video script
        # 生成完整视频脚本
        print(f"\n  Generating full VideoScript for MoneyPrinterTurbo...")
        video_script = bridge.to_video_script(
            screenplay,
            music_mood="cinematic jazz",
            voiceover_style="film noir narration",
        )

        video_script_path = os.path.join(
            output_dir, f"{screenplay.title.replace(' ', '_')}_video_script.json"
        )
        video_script.export(video_script_path)
        print(f"  Video script saved to: {video_script_path}")
        print(f"  Total estimated duration: {video_script.total_duration}s")
        print(f"  Scenes in video script: {len(video_script.scenes)}")

    print("\n" + "=" * 60)
    print("Generation complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
