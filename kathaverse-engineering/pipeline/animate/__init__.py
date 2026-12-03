"""Animated-episode renderer for scene-based scripts (Kathaverse).

Reads an episode JSON (channels/<channel>/episodes/<id>.json) plus the channel's
manifest.json (characters and backgrounds as SVG), makes the voices with edge-tts, animates
flat 2D cut-out characters (motion paths, blinking, lip-flap driven by the voice audio),
adds captions and music, and writes work/<id>/render/video.mp4. Free tools only:
resvg (SVG to PNG), Pillow, FFmpeg, edge-tts.
"""
