"""Command-line interface argument parsing."""

import argparse
import re
from pathlib import Path


def parse_size(s: str) -> tuple[int, int]:
    """Parse size string in format WxH."""
    m = re.match(r"^\s*(\d+)\s*[xX]\s*(\d+)\s*$", s)
    if not m:
        raise argparse.ArgumentTypeError("Size must look like 1920x1080")
    return int(m.group(1)), int(m.group(2))


def parse_motions(s: str) -> list[str] | None:
    """Parse motion types from comma-separated string."""
    if s.lower() == "random":
        return None
    motions = [m.strip().lower() for m in s.split(",")]
    valid_motions = {"pan", "zoom", "bounce"}
    for motion in motions:
        if motion not in valid_motions:
            raise argparse.ArgumentTypeError(
                f"Invalid motion '{motion}'. Must be one of: {', '.join(valid_motions)}"
            )
    return motions


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Create a mockup video from images with motion effects and transitions."
    )
    
    parser.add_argument(
        "images",
        nargs="+",
        help="Input image paths (one or more)",
    )
    
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output video path (default: same as first image with .mp4 extension)",
    )
    
    parser.add_argument(
        "--duration",
        "-d",
        type=float,
        default=15.0,
        help="Total video duration in seconds (default: 10, range: 5-15)",
    )
    
    parser.add_argument(
        "--size",
        type=parse_size,
        default=(1080, 1350),
        help="Video resolution WxH (default: 1080x1350 for 4:5 aspect ratio)",
    )
    
    parser.add_argument(
        "--motion",
        type=parse_motions,
        default=None,
        help="Motion types: comma-separated list (pan,zoom,bounce) or 'random' (default: random)",
    )
    
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="Frames per second (default: 30)",
    )
    
    parser.add_argument(
        "--transition",
        type=str,
        choices=["fade", "slide", "none"],
        default="fade",
        help="Transition type between images (default: fade)",
    )
    
    parser.add_argument(
        "--codec",
        type=str,
        default="libx264",
        help="FFmpeg codec (default: libx264)",
    )
    
    parser.add_argument(
        "--crf",
        type=int,
        default=23,
        help="FFmpeg CRF quality (lower is better, default: 23)",
    )
    
    parser.add_argument(
        "--preset",
        type=str,
        default="medium",
        help="FFmpeg preset (default: medium)",
    )
    
    return parser.parse_args()


def validate_arguments(args: argparse.Namespace) -> None:
    """Validate parsed arguments."""
    if args.duration < 5 or args.duration > 15:
        raise ValueError(f"Duration must be between 5 and 15 seconds, got {args.duration}")
    
    if not args.images:
        raise ValueError("At least one image must be provided")
    
    image_paths = [Path(img) for img in args.images]
    for img_path in image_paths:
        if not img_path.exists():
            raise FileNotFoundError(f"Image file not found: {img_path}")
        if not img_path.is_file():
            raise ValueError(f"Path is not a file: {img_path}")
    
    if args.motion is not None and len(args.motion) != len(image_paths):
        raise ValueError(
            f"Motion count ({len(args.motion)}) must match image count ({len(image_paths)})"
        )
    
    if args.fps < 1:
        raise ValueError(f"FPS must be at least 1, got {args.fps}")



