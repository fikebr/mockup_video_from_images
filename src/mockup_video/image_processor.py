"""Image loading and processing utilities."""

import logging
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from moviepy import ImageClip

logger = logging.getLogger(__name__)


def get_image_size(path: Path) -> tuple[int, int]:
    """Get image dimensions after EXIF orientation correction."""
    try:
        im = Image.open(path)
        try:
            im = ImageOps.exif_transpose(im)
        except Exception:
            pass
        return im.size
    except Exception as e:
        logger.error(f"Failed to get image size for {path}: {e}")
        raise


def load_image_clip(path: Path) -> ImageClip:
    """Load image, auto-rotate via EXIF, preserving original aspect ratio."""
    try:
        im = Image.open(path)
        logger.debug(f"Loaded image: {path}, size: {im.size}, mode: {im.mode}")
        
        try:
            im = ImageOps.exif_transpose(im)
            logger.debug("Applied EXIF orientation")
        except Exception as e:
            logger.warning(f"Could not apply EXIF orientation: {e}")
        
        if im.mode != "RGB":
            im = im.convert("RGB")
            logger.debug("Converted to RGB")
        
        img_array = np.array(im)
        return ImageClip(img_array)
    except Exception as e:
        logger.error(f"Failed to load image {path}: {e}")
        raise

