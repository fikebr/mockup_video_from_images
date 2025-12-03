"""Main video generation orchestration."""

import logging
from pathlib import Path

from moviepy import concatenate_videoclips

from .motions import create_motion_clip, get_random_motion

logger = logging.getLogger(__name__)


def generate_video(
    image_paths: list[Path],
    output_path: Path,
    target_w: int,
    target_h: int,
    total_duration: float,
    motion_types: list[str] | None = None,
    transition_type: str = "none",
    fps: int = 30,
    codec: str = "libx264",
    crf: int = 23,
    preset: str = "medium",
) -> None:
    """Generate a video from images with motion effects and transitions."""
    if not image_paths:
        raise ValueError("No images provided")
    
    if total_duration < 5 or total_duration > 15:
        raise ValueError(f"Duration {total_duration}s must be between 5 and 15 seconds")
    
    per_image_duration = total_duration / len(image_paths)
    
    logger.info(f"Generating video: {len(image_paths)} images, {total_duration}s total")
    logger.info(f"Per-image duration: {per_image_duration:.2f}s")
    
    if motion_types is None:
        from .image_processor import get_image_size
        motion_types = []
        for image_path in image_paths:
            try:
                img_w, img_h = get_image_size(image_path)
                is_horizontal = img_w > img_h
                if is_horizontal:
                    # Force pan for horizontal images
                    motion_types.append("pan")
                    logger.debug(f"Horizontal image {image_path.name}: forcing pan motion")
                else:
                    # Allow random motion for vertical/square images
                    motion_types.append(get_random_motion(image_path))
            except Exception as e:
                logger.warning(f"Could not check aspect ratio for {image_path}: {e}, using random motion")
                motion_types.append(get_random_motion())
        logger.info(f"Using random motions: {motion_types}")
    else:
        if len(motion_types) != len(image_paths):
            raise ValueError(
                f"Motion count ({len(motion_types)}) must match image count ({len(image_paths)})"
            )
        # Validate that horizontal images only use pan
        from .image_processor import get_image_size
        for i, (image_path, motion_type) in enumerate(zip(image_paths, motion_types)):
            try:
                img_w, img_h = get_image_size(image_path)
                is_horizontal = img_w > img_h
                if is_horizontal and motion_type != "pan":
                    logger.warning(
                        f"Horizontal image {image_path.name} cannot use '{motion_type}' motion, "
                        f"changing to 'pan'"
                    )
                    motion_types[i] = "pan"
            except Exception:
                pass
        logger.info(f"Using specified motions: {motion_types}")
    
    clips = []
    for i, (image_path, motion_type) in enumerate(zip(image_paths, motion_types)):
        logger.info(f"Processing image {i+1}/{len(image_paths)}: {image_path.name} ({motion_type})")
        try:
            clip = create_motion_clip(
                image_path, target_w, target_h, per_image_duration, motion_type, fps
            )
            clips.append(clip)
        except Exception as e:
            logger.error(f"Failed to process image {image_path}: {e}")
            raise
    
    logger.info("Concatenating clips without transitions")
    video = concatenate_videoclips(clips, method="compose")
    
    logger.info(f"Writing video to {output_path}")
    try:
        video.write_videofile(
            str(output_path),
            fps=fps,
            codec=codec,
            audio=False,
            preset=preset,
            ffmpeg_params=["-crf", str(crf)],
            logger=None,
        )
        logger.info("Video generation complete")
        
        file_size_mb = output_path.stat().st_size / (1024 * 1024)
        logger.info(f"Output file size: {file_size_mb:.2f} MB")
        if file_size_mb > 100:
            logger.warning(f"Output file size ({file_size_mb:.2f} MB) exceeds 100 MB limit")
    except Exception as e:
        logger.error(f"Failed to write video: {e}")
        raise
    finally:
        video.close()

