---
name: video-render
description: Render and verify a reviewed product video edit using local FFmpeg and FFprobe.
---

# Video Render

Render only the selected plan after `edit-reviewer` has validated it against the analysis. Run
FFmpeg locally; never send footage to an external service. Verify source files and output paths
before processing and do not overwrite existing user files without permission.

## Render

1. Check that FFmpeg and FFprobe are available. Confirm each clip's source file, exact bounds, and
   audio-stream presence against the analysis and FFprobe. Use the user's requested output
   specifications, or default to a 1080x1920 vertical MP4, 30 fps, H.264 video, and AAC audio.
2. Create a new, unique working directory under `temp/` for the normalized clips and use numbered
   filenames in plan order. For each clip, set `START` to its source start time and `DURATION` to
   `end_seconds - start_seconds`. Transcode it using one of these commands, substituting actual
   paths and numeric values. Input seeking with `-ss` before `-i` is accurate during transcoding.

   Source with audio:

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -ss START -i "input\source.mp4" -t DURATION -map 0:v:0 -map 0:a:0 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p" -af "aresample=48000,apad" -c:v libx264 -c:a aac -ar 48000 -ac 2 "temp\work\clip_0001.mp4"
   ```

   Source without audio:

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -ss START -i "input\source.mp4" -f lavfi -i "anullsrc=r=48000:cl=stereo" -t DURATION -map 0:v:0 -map 1:a:0 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p" -c:v libx264 -c:a aac -ar 48000 -ac 2 "temp\work\clip_0001.mp4"
   ```

   Adapt the filter's dimensions and frame rate to requested specifications. Stop on any FFmpeg
   error or missing clip; never concatenate partial results.
3. In the working directory create a UTF-8 concat file listing only generated clip names in plan
   order, for example:

   ```text
   file 'clip_0001.mp4'
   file 'clip_0002.mp4'
   ```

   Concatenate without re-encoding:

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -f concat -safe 1 -i "temp\work\clips.txt" -c copy "output\final.mp4"
   ```

4. Probe the result with `ffprobe -v error -show_format -show_streams -of json "output\final.mp4"`.
   Check container, dimensions, frame rate, codecs, audio presence, and duration against the plan
   and requested specifications. Allow only normal frame and audio-packet rounding in duration;
   investigate larger differences rather than claiming success.
5. Visually inspect the output, including cut boundaries, and listen for audio issues when the
   environment allows. If viewing or audio playback is unavailable, explicitly report what could
   not be checked. Retain the selected plan and report the output path and validation results.
