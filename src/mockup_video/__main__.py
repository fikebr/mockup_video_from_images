"""Main entry point for the mockup video generator."""

import logging
import sys
from pathlib import Path

from .cli import parse_arguments, validate_arguments
from .generator import generate_video
from .logger import setup_logging

logger = logging.getLogger(__name__)


def main() -> None:
    """Main entry point."""
    try:
        log = setup_logging()
        logger.info("Starting mockup video generator")
        
        args = parse_arguments()
        validate_arguments(args)
        
        image_paths = [Path(img) for img in args.images]
        
        if args.output is None:
            output_path = image_paths[0].with_suffix(".mp4")
        else:
            output_path = Path(args.output)
        
        target_w, target_h = args.size
        
        logger.info(f"Input images: {len(image_paths)}")
        logger.info(f"Output: {output_path}")
        logger.info(f"Resolution: {target_w}x{target_h}")
        logger.info(f"Duration: {args.duration}s")
        logger.info(f"FPS: {args.fps}")
        logger.info(f"Motion: {args.motion if args.motion else 'random'}")
        logger.info(f"Transition: {args.transition}")
        
        generate_video(
            image_paths=image_paths,
            output_path=output_path,
            target_w=target_w,
            target_h=target_h,
            total_duration=args.duration,
            motion_types=args.motion,
            transition_type=args.transition,
            fps=args.fps,
            codec=args.codec,
            crf=args.crf,
            preset=args.preset,
        )
        
        logger.info("Video generation completed successfully")
        sys.exit(0)
        
    except KeyboardInterrupt:
        logger.warning("Interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

