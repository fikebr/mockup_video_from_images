"""Transition effect implementations between video clips."""

import logging

from moviepy import CompositeVideoClip, VideoClip, vfx

logger = logging.getLogger(__name__)


def apply_fade_transition(
    clip1: VideoClip, clip2: VideoClip, transition_duration: float = 0.5
) -> VideoClip:
    """Apply a crossfade transition between two clips."""
    if transition_duration <= 0:
        return clip1
    
    fade_duration = min(transition_duration, clip1.duration, clip2.duration)
    
    clip1_fade = clip1.with_effects([vfx.FadeOut(fade_duration)])
    clip2_fade = clip2.with_effects([vfx.FadeIn(fade_duration)])
    
    clip2_fade = clip2_fade.with_start(clip1.duration - fade_duration)
    
    final = CompositeVideoClip([clip1_fade, clip2_fade], size=clip1.size)
    logger.debug(f"Applied fade transition: {fade_duration}s")
    return final


def apply_slide_transition(
    clip1: VideoClip,
    clip2: VideoClip,
    transition_duration: float = 0.5,
    direction: str = "right",
) -> VideoClip:
    """Apply a slide transition between two clips."""
    if transition_duration <= 0:
        return clip1
    
    fade_duration = min(transition_duration, clip1.duration, clip2.duration)
    w, h = clip1.size
    
    def get_clip1_position(t):
        if t >= clip1.duration - fade_duration:
            progress = (t - (clip1.duration - fade_duration)) / fade_duration
            if direction == "right":
                return (-w * progress, "center")
            elif direction == "left":
                return (w * progress, "center")
            elif direction == "up":
                return ("center", h * progress)
            else:
                return ("center", -h * progress)
        return ("center", "center")
    
    def get_clip2_position(t):
        if t < fade_duration:
            progress = t / fade_duration
            if direction == "right":
                return (w * (1 - progress), "center")
            elif direction == "left":
                return (-w * (1 - progress), "center")
            elif direction == "up":
                return ("center", -h * (1 - progress))
            else:
                return ("center", h * (1 - progress))
        return ("center", "center")
    
    clip1_slide = clip1.with_position(get_clip1_position)
    clip2_slide = clip2.with_position(get_clip2_position)
    clip2_slide = clip2_slide.with_start(clip1.duration - fade_duration)
    
    final = CompositeVideoClip([clip1_slide, clip2_slide], size=clip1.size)
    logger.debug(f"Applied slide transition: {direction}, {fade_duration}s")
    return final

