#!/usr/bin/env python3
"""
GestuMagic Main Entry
Supports two modes:
  python main.py --mode mouse   # Gesture mouse
  python main.py --mode volume  # Gesture volume
Optionally specify input source (camera or local video) and output directory.
"""
import argparse
import os
import sys

# Add project root to PYTHONPATH to ensure consistent module imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.gesture_mouse import GestureMouse
from modules.gesture_volume import GestureVolume


def parse_opt():
    parser = argparse.ArgumentParser(description="GestuMagic: Hand Gesture Mouse/Volume Control")
    parser.add_argument(
        "--mode",
        choices=["mouse", "volume"],
        default="mouse",
        help="Select function mode: mouse (gesture mouse) or volume (gesture volume)",
    )
    parser.add_argument(
        "--source",
        default=0,
        help="Video source; 0 for default camera, or local video path like 'data/input/demo.mp4'",
    )
    parser.add_argument(
        "--output-dir",
        default="data/output",
        help="Directory to save output videos (only for local videos), default 'data/output'",
    )
    return parser.parse_args()


def main():
    args = parse_opt()

    # Create output directory (if needed for local video mode)
    if isinstance(args.source, str) and os.path.isfile(args.source):
        os.makedirs(args.output_dir, exist_ok=True)

    if args.mode == "mouse":
        controller = GestureMouse(source=args.source, save_dir=args.output_dir)
    else:
        controller = GestureVolume(source=args.source, save_dir=args.output_dir)

    controller.run()


if __name__ == "__main__":
    main()