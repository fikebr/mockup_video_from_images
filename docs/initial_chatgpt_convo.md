Got it—here’s a clean MoviePy script that takes 5 images and makes a video that cycles through them, giving each image a slow pan left→right or right→left over **10% of the image** (auto-switches to a gentle vertical pan if there isn’t enough horizontal slack).

```python
#!/usr/bin/env python3
"""
make_pan_video.py

Create a slideshow video from 5 images.
Each image slowly pans L→R or R→L (alternating) across 10% of its image size.
If the image doesn't have enough horizontal slack, it will pan vertically.

Requirements:
    pip install moviepy pillow

Usage:
    python make_pan_video.py img1.jpg img2.jpg img3.jpg img4.jpg img5.jpg \
        --out out.mp4 --size 1920x1080 --duration 6 --fps 30 --pan 0.10
"""

import argparse
import re
from pathlib import Path

from PIL import Image
from moviepy.editor import ImageClip, CompositeVideoClip, concatenate_videoclips, vfx


def parse_size(s: str):
    m = re.match(r"^\s*(\d+)\s*[xX]\s*(\d+)\s*$", s)
    if not m:
        raise argparse.ArgumentTypeError("Size must look like 1920x1080")
    return int(m.group(1)), int(m.group(2))


def load_resized_image_clip(path: Path, target_w: int, target_h: int) -> ImageClip:
    """
    Load image, auto-rotate via EXIF, and resize with 'cover' behavior:
    scaled so that both dimensions are >= target, no letterboxing.
    """
    im = Image.open(path)
    # Auto-orient based on EXIF (Pillow >= 9 handles ._getexif() gracefully)
    try:
        im = ImageOps.exif_transpose(im)
    except Exception:
        pass

    src_w, src_h = im.size
    scale = max(target_w / src_w, target_h / src_h)
    new_w, new_h = int(src_w * scale + 0.5), int(src_h * scale + 0.5)
    im = im.resize((new_w, new_h), Image.LANCZOS)

    # Convert to RGB to avoid issues with some codecs
    if im.mode != "RGB":
        im = im.convert("RGB")

    return ImageClip(im)


def make_pan_clip(
    image_path: Path,
    target_w: int,
    target_h: int,
    duration: float,
    pan_fraction: float,
    direction_lr: bool,
    fps: int,
) -> CompositeVideoClip:
    """
    Returns a clip of size (target_w, target_h) with a gentle pan motion.
    Prefers horizontal pan; falls back to vertical if needed.
    """
    base = load_resized_image_clip(image_path, target_w, target_h)

    # After cover-resize, compute slack beyond frame
    resized_w, resized_h = base.size
    slack_w = max(0, resized_w - target_w)
    slack_h = max(0, resized_h - target_h)

    # How much to travel (in pixels) limited to 10% of the resized image dimension
    # and also limited by available slack so the crop never leaves the image.
    max_horiz_travel = min(int(pan_fraction * resized_w), slack_w)
    max_vert_travel = min(int(pan_fraction * resized_h), slack_h)

    horiz = max_horiz_travel >= 1
    vert = not horiz and (max_vert_travel >= 1)

    if horiz:
        # Start x depends on direction; y is centered
        if direction_lr:
            start_x, end_x = 0, max_horiz_travel
        else:
            start_x, end_x = max_horiz_travel, 0
        y1 = (resized_h - target_h) // 2

        def x1_at(t):
            return start_x + (end_x - start_x) * (t / duration)

        moving = base.fx(
            vfx.crop,
            x1=lambda t: x1_at(t),
            y1=y1,
            width=target_w,
            height=target_h,
        ).set_duration(duration)
    elif vert:
        # Vertical pan if not enough horizontal slack
        x1 = (resized_w - target_w) // 2
        # L→R means top→bottom; R→L means bottom→top (just to alternate)
        if direction_lr:
            start_y, end_y = 0, max_vert_travel
        else:
            start_y, end_y = max_vert_travel, 0

        def y1_at(t):
            return start_y + (end_y - start_y) * (t / duration)

        moving = base.fx(
            vfx.crop,
            x1=x1,
            y1=lambda t: y1_at(t),
            width=target_w,
            height=target_h,
        ).set_duration(duration)
    else:
        # No slack; just center-crop (no motion)
        x1 = (resized_w - target_w) // 2
        y1 = (resized_h - target_h) // 2
        moving = base.fx(
            vfx.crop,
            x1=x1,
            y1=y1,
            width=target_w,
            height=target_h,
        ).set_duration(duration)

    # Ensure exact output size
    final = CompositeVideoClip([moving.set_position(("center", "center"))], size=(target_w, target_h))
    final = final.set_duration(duration).set_fps(fps)
    return final


def main():
    ap = argparse.ArgumentParser(description="Create a gently panning slideshow video from images.")
    ap.add_argument("images", nargs=5, help="Five image paths (order = video order)")
    ap.add_argument("--out", default="slideshow.mp4", help="Output video path (mp4)")
    ap.add_argument("--size", type=parse_size, default=(1920, 1080), help="Video size WxH (default 1920x1080)")
    ap.add_argument("--duration", type=float, default=6.0, help="Seconds per image (default 6)")
    ap.add_argument("--fps", type=int, default=30, help="Frames per second (default 30)")
    ap.add_argument("--pan", type=float, default=0.10, help="Pan fraction of image dimension (default 0.10 = 10%)")
    ap.add_argument("--codec", default="libx264", help="FFmpeg codec (default libx264)")
    ap.add_argument("--crf", default="18", help="FFmpeg CRF quality (lower is better; default 18)")
    ap.add_argument("--preset", default="medium", help="FFmpeg preset (default medium)")
    args = ap.parse_args()

    W, H = args.size
    paths = [Path(p) for p in args.images]

    clips = []
    # Alternate directions: True = L→R (or top→bottom), False = R→L (or bottom→top)
    for i, p in enumerate(paths):
        direction_lr = (i % 2 == 0)  # even index: L→R; odd index: R→L
        clip = make_pan_clip(
            image_path=p,
            target_w=W,
            target_h=H,
            duration=args.duration,
            pan_fraction=args.pan,
            direction_lr=direction_lr,
            fps=args.fps,
        )
        clips.append(clip)

    video = concatenate_videoclips(clips, method="compose")
    video.write_videofile(
        args.out,
        fps=args.fps,
        codec=args.codec,
        audio=False,
        preset=args.preset,
        ffmpeg_params=["-crf", str(args.crf)],
    )


if __name__ == "__main__":
    main()
```

**Notes & tips**

* The script uses a “cover” fit so the frame is always full; it then crops a moving window to create the pan.
* It alternates directions automatically across the 5 images.
* Change `--pan` to tweak the travel (e.g., `--pan 0.08` for 8%).
* If an image doesn’t have enough extra width for a horizontal pan, it will pan vertically instead (same 10% rule).
* Common examples:

  * 1080p, 6s per image:
    `python make_pan_video.py a.jpg b.jpg c.jpg d.jpg e.jpg --out out.mp4 --size 1920x1080 --duration 6`
  * Square 1080×1080 for social:
    `python make_pan_video.py a.jpg b.jpg c.jpg d.jpg e.jpg --out square.mp4 --size 1080x1080 --duration 5 --fps 30`

Want me to tailor it for a different resolution, add crossfades between images, or include background music?
