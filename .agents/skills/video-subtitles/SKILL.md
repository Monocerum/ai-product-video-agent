---
name: video-subtitles
description: Create and integrate timed subtitles or captions into edited product videos. Only use when the user explicitly requests subtitles or captions in their instruction.
---

# Video Subtitle Creation and Integration

This skill belongs to the separate `video-subtitle-agent` and **must only be used when the user explicitly asks to add subtitles or captions** in their instruction. If the user does not request subtitles, do not generate or render any subtitles or captions.

## 1. Verify authorization and inputs

1. Confirm that the user's instruction explicitly requests subtitles or captions. If not, stop immediately and do not modify the video.
2. Require the rendered (or planned) video path, its duration and dimensions (`1080x1920` default), and the verified `scene-analysis.json` / audio transcript evidence.

## 2. Create timed subtitles

1. Draft concise, accurate subtitle entries (`start_sec`, `end_sec`, `text`) strictly grounded in audible speech or verified visible evidence. Never invent product claims, specs, or features not supported by the source footage.
2. Keep subtitle timing within `[0, duration_sec]`, non-overlapping, and aligned to scene/speech boundaries.
3. Save the subtitle file under `temp/` (for example `temp/<run-id>_subtitles.srt` or `temp/<run-id>_captions.json`).

## 3. Integrate subtitles into the video

1. Burn or mux the subtitles into a new output file under `output/` (never overwrite the un-subtitled render without permission), preserving upright `1080x1920`, `30 fps`, H.264, and AAC audio.
2. Place subtitles in a clean, readable safe zone (for example, lower-middle safe area with high-contrast text and subtle box/outline) so they do not obscure key product parts or demonstrations.
3. Report the subtitle file path, output video path, and any unverified audio/visual details back to the main agent for `video-review` verification.
