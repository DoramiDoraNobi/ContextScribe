#!/usr/bin/env python3
"""
ContextScribe CLI - Style-Aware AI Writing Assistant
Usage:
    python cli.py extract --file <path> --save-as <name>
    python cli.py generate --style <name> --topic <topic>
    python cli.py blend --style-a <name> --style-b <name> --topic <topic>
    python cli.py transfer --file <path> --to-style <name>
    python cli.py list-styles
"""

import argparse
import os
import json
from core.extractor import StyleExtractor
from core.generator import StyleGenerator
from core.style_profile import StyleProfile
from core.style_transfer import StyleTransferEngine

LIBRARY_DIR = os.path.join(os.path.dirname(__file__), "library", "authors")


def load_profile(name: str) -> StyleProfile:
    """Load a profile from storage or library."""
    try:
        return StyleProfile.load(name)
    except FileNotFoundError:
        pass
    
    library_path = os.path.join(LIBRARY_DIR, f"{name}.json")
    if os.path.exists(library_path):
        with open(library_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return StyleProfile(**data)
    
    raise FileNotFoundError(f"Profile '{name}' not found in storage or library.")


def cmd_extract(args):
    """Extract style from a file and optionally save it."""
    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' not found.")
        return
    
    with open(args.file, "r", encoding="utf-8") as f:
        text = f.read()
    
    print(f"[Extracting] Analyzing style from '{args.file}'...")
    extractor = StyleExtractor()
    profile = extractor.extract(text)
    
    print(f"\n[Profile Summary]: {profile.summary}")
    print(f"[Tone]: {profile.tone}")
    print(f"[Voice]: {profile.voice}")
    
    if args.save_as:
        path = profile.save(args.save_as)
        print(f"\n[Saved] Profile saved to: {path}")
    else:
        print("\n(Use --save-as <name> to save this profile for later)")


def cmd_generate(args):
    """Generate text using a saved style profile."""
    try:
        profile = load_profile(args.style)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return
    
    print(f"[Generating] Using style '{args.style}'...")
    print(f"[Topic]: {args.topic}")
    
    generator = StyleGenerator()
    result = generator.generate(profile, args.topic)
    
    print(f"\n--- Result ---\n{result}")


def cmd_blend(args):
    """Blend two styles and generate text."""
    try:
        profile_a = load_profile(args.style_a)
        profile_b = load_profile(args.style_b)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return
    
    print(f"[Blending] '{args.style_a}' x '{args.style_b}'...")
    print(f"[Topic]: {args.topic}")
    
    instructions = args.instructions or f"Blend the unique voice of {args.style_a} with the stylistic elements of {args.style_b}."
    
    generator = StyleGenerator()
    result = generator.generate_blended(profile_a, profile_b, instructions, args.topic)
    
    print(f"\n--- Blended Result ---\n{result}")


def cmd_transfer(args):
    """Transfer existing text to a different style."""
    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' not found.")
        return
    
    try:
        target_style = load_profile(args.to_style)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return
    
    with open(args.file, "r", encoding="utf-8") as f:
        original_text = f.read()
    
    print(f"[Transferring] '{args.file}' → style '{args.to_style}'...")
    print(f"[Original Length]: {len(original_text)} chars")
    
    engine = StyleTransferEngine()
    result = engine.transfer(original_text, target_style)
    
    print(f"\n--- Transferred Result ---\n{result}")
    
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"\n[Saved] Output saved to: {args.output}")


def cmd_list_styles(args):
    """List all available styles."""
    print("=== Available Styles ===\n")
    
    saved = StyleProfile.list_saved()
    print("[Your Saved Profiles]:")
    if saved:
        for name in saved:
            print(f"  - {name}")
    else:
        print("  (none)")
    
    print("\n[Pre-built Author Library]:")
    if os.path.exists(LIBRARY_DIR):
        for f in os.listdir(LIBRARY_DIR):
            if f.endswith(".json"):
                print(f"  - {f.replace('.json', '')}")
    else:
        print("  (none)")


def main():
    parser = argparse.ArgumentParser(
        description="ContextScribe - Style-Aware AI Writing Assistant"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Extract command
    extract_parser = subparsers.add_parser("extract", help="Extract style from a text file")
    extract_parser.add_argument("--file", "-f", required=True, help="Path to text file")
    extract_parser.add_argument("--save-as", "-s", help="Name to save the profile as")
    
    # Generate command
    gen_parser = subparsers.add_parser("generate", help="Generate text using a style")
    gen_parser.add_argument("--style", "-s", required=True, help="Style profile name")
    gen_parser.add_argument("--topic", "-t", required=True, help="Topic to write about")
    
    # Blend command
    blend_parser = subparsers.add_parser("blend", help="Blend two styles")
    blend_parser.add_argument("--style-a", "-a", required=True, help="First style profile")
    blend_parser.add_argument("--style-b", "-b", required=True, help="Second style profile")
    blend_parser.add_argument("--topic", "-t", required=True, help="Topic to write about")
    blend_parser.add_argument("--instructions", "-i", help="Custom blending instructions")
    
    # Transfer command (NEW)
    transfer_parser = subparsers.add_parser("transfer", help="Transfer text to a different style")
    transfer_parser.add_argument("--file", "-f", required=True, help="Path to text file to transfer")
    transfer_parser.add_argument("--to-style", "-s", required=True, help="Target style profile name")
    transfer_parser.add_argument("--output", "-o", help="Optional output file path")
    
    # List styles command
    subparsers.add_parser("list-styles", help="List all available styles")
    
    args = parser.parse_args()
    
    if args.command == "extract":
        cmd_extract(args)
    elif args.command == "generate":
        cmd_generate(args)
    elif args.command == "blend":
        cmd_blend(args)
    elif args.command == "transfer":
        cmd_transfer(args)
    elif args.command == "list-styles":
        cmd_list_styles(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

