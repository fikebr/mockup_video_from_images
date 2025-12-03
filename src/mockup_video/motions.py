"""Motion effect implementations for video clips."""

import logging
import math
import random
from pathlib import Path

from moviepy import CompositeVideoClip, vfx

from .image_processor import load_image_clip

logger = logging.getLogger(__name__)


def create_pan_clip(
    image_path: Path,
    target_w: int,
    target_h: int,
    duration: float,
    pan_fraction: float = 0.10,
    direction_lr: bool = True,
    fps: int = 30,
) -> CompositeVideoClip:
    """Create a clip with panning motion to show the whole image."""
    base = load_image_clip(image_path).with_duration(duration).with_fps(fps)
    
    img_w, img_h = base.size
    
    # Determine if we pan horizontally or vertically based on image aspect ratio
    # If image is wider than target aspect ratio, pan horizontally
    # If image is taller, pan vertically
    img_aspect = img_w / img_h
    target_aspect = target_w / target_h
    
    if img_aspect > target_aspect:
        # Pan horizontally to show full width
        # Calculate how much we need to pan (from left edge to right edge)
        # We show a window of target_w width, moving across the image
        max_travel = img_w - target_w
        if max_travel > 0:
            if direction_lr:
                start_x, end_x = 0, max_travel
            else:
                start_x, end_x = max_travel, 0
            y1 = (img_h - target_h) // 2
            
            def crop_frame(get_frame, t):
                x1 = int(start_x + (end_x - start_x) * (t / duration))
                frame = get_frame(t)
                # Ensure we don't go out of bounds
                x1 = max(0, min(x1, img_w - target_w))
                return frame[y1:y1+target_h, x1:x1+target_w]
            
            moving = base.transform(crop_frame)
            logger.debug(f"Created horizontal pan: {direction_lr}, travel: {max_travel}px")
        else:
            # Image fits in target size, just center it
            x1 = (img_w - target_w) // 2
            y1 = (img_h - target_h) // 2
            
            def crop_frame(get_frame, t):
                frame = get_frame(t)
                return frame[y1:y1+target_h, x1:x1+target_w]
            
            moving = base.transform(crop_frame)
            logger.debug("No horizontal pan needed (image fits)")
    else:
        # Pan vertically to show full height
        max_travel = img_h - target_h
        if max_travel > 0:
            x1 = (img_w - target_w) // 2
            if direction_lr:
                start_y, end_y = 0, max_travel
            else:
                start_y, end_y = max_travel, 0
            
            def crop_frame(get_frame, t):
                y1_pos = int(start_y + (end_y - start_y) * (t / duration))
                frame = get_frame(t)
                # Ensure we don't go out of bounds
                y1_pos = max(0, min(y1_pos, img_h - target_h))
                return frame[y1_pos:y1_pos+target_h, x1:x1+target_w]
            
            moving = base.transform(crop_frame)
            logger.debug(f"Created vertical pan: {direction_lr}, travel: {max_travel}px")
        else:
            # Image fits in target size, just center it
            x1 = (img_w - target_w) // 2
            y1 = (img_h - target_h) // 2
            
            def crop_frame(get_frame, t):
                frame = get_frame(t)
                return frame[y1:y1+target_h, x1:x1+target_w]
            
            moving = base.transform(crop_frame)
            logger.debug("No vertical pan needed (image fits)")
    
    final = CompositeVideoClip(
        [moving.with_position(("center", "center"))], size=(target_w, target_h)
    )
    final = final.with_duration(duration).with_fps(fps)
    return final


def create_zoom_clip(
    image_path: Path,
    target_w: int,
    target_h: int,
    duration: float,
    zoom_in: bool = True,
    zoom_factor: float = 0.10,
    fps: int = 30,
) -> CompositeVideoClip:
    """Create a clip with zoom in or zoom out motion, preserving aspect ratio."""
    import numpy as np
    from PIL import Image
    
    base = load_image_clip(image_path).with_duration(duration).with_fps(fps)
    img_w, img_h = base.size
    
    # Calculate scale factors to fit image in target size
    scale_w = target_w / img_w
    scale_h = target_h / img_h
    base_scale = min(scale_w, scale_h)  # Scale to fit
    
    if zoom_in:
        start_scale = base_scale
        end_scale = base_scale * (1.0 + zoom_factor)
    else:
        start_scale = base_scale * (1.0 + zoom_factor)
        end_scale = base_scale
    
    def zoom_frame(get_frame, t):
        scale = start_scale + (end_scale - start_scale) * (t / duration)
        crop_w = int(img_w * scale)
        crop_h = int(img_h * scale)
        
        # Center the crop
        x1 = (img_w - crop_w) // 2
        y1 = (img_h - crop_h) // 2
        
        frame = get_frame(t)
        # Ensure bounds
        x1 = max(0, min(x1, img_w - crop_w))
        y1 = max(0, min(y1, img_h - crop_h))
        crop_w = min(crop_w, img_w - x1)
        crop_h = min(crop_h, img_h - y1)
        
        cropped = frame[y1:y1+crop_h, x1:x1+crop_w]
        
        # Resize to target size
        pil_img = Image.fromarray(cropped)
        resized = pil_img.resize((target_w, target_h), Image.LANCZOS)
        return np.array(resized)
    
    moving = base.transform(zoom_frame)
    
    final = CompositeVideoClip(
        [moving.with_position(("center", "center"))], size=(target_w, target_h)
    )
    final = final.with_duration(duration).with_fps(fps)
    logger.debug(f"Created zoom clip: {'in' if zoom_in else 'out'}")
    return final


def create_bounce_clip(
    image_path: Path,
    target_w: int,
    target_h: int,
    duration: float,
    bounce_amount: float = 0.02,
    fps: int = 30,
) -> CompositeVideoClip:
    """Create a clip with subtle vertical bounce animation, preserving aspect ratio."""
    base = load_image_clip(image_path).with_duration(duration).with_fps(fps)
    
    img_w, img_h = base.size
    x1 = (img_w - target_w) // 2
    center_y = (img_h - target_h) // 2
    max_bounce = int(bounce_amount * target_h)
    
    def crop_frame(get_frame, t):
        bounce_cycle = 2.0
        cycles = (t / duration) * (duration / bounce_cycle)
        offset = int(max_bounce * math.sin(cycles * math.pi * 2))
        y1_pos = center_y + offset
        # Ensure bounds
        y1_pos = max(0, min(y1_pos, img_h - target_h))
        frame = get_frame(t)
        return frame[y1_pos:y1_pos+target_h, x1:x1+target_w]
    
    moving = base.transform(crop_frame)
    
    final = CompositeVideoClip(
        [moving.with_position(("center", "center"))], size=(target_w, target_h)
    )
    final = final.with_duration(duration).with_fps(fps)
    logger.debug("Created bounce clip")
    return final


MOTION_TYPES = {
    "pan": create_pan_clip,
    "zoom": create_zoom_clip,
    "bounce": create_bounce_clip,
}


def get_random_motion(image_path: Path | None = None) -> str:
    """Return a random motion type, filtered by image aspect ratio if provided."""
    available_motions = list(MOTION_TYPES.keys())
    
    if image_path is not None:
        from .image_processor import get_image_size
        try:
            img_w, img_h = get_image_size(image_path)
            is_horizontal = img_w > img_h
            
            if is_horizontal:
                # Horizontal images: only allow pan motion
                available_motions = ["pan"]
                logger.debug(f"Horizontal image ({img_w}x{img_h}): restricting to pan motion")
            else:
                # Vertical or square images: allow all motions
                logger.debug(f"Vertical/square image ({img_w}x{img_h}): allowing all motions")
        except Exception as e:
            logger.warning(f"Could not determine image aspect ratio: {e}, using all motions")
    
    return random.choice(available_motions)


def create_motion_clip(
    image_path: Path,
    target_w: int,
    target_h: int,
    duration: float,
    motion_type: str,
    fps: int = 30,
) -> CompositeVideoClip:
    """Create a clip with the specified motion effect."""
    if motion_type == "pan":
        direction_lr = random.choice([True, False])
        return create_pan_clip(
            image_path, target_w, target_h, duration, direction_lr=direction_lr, fps=fps
        )
    elif motion_type == "zoom":
        zoom_in = random.choice([True, False])
        return create_zoom_clip(
            image_path, target_w, target_h, duration, zoom_in=zoom_in, fps=fps
        )
    elif motion_type == "bounce":
        return create_bounce_clip(image_path, target_w, target_h, duration, fps=fps)
    else:
        raise ValueError(f"Unknown motion type: {motion_type}")

