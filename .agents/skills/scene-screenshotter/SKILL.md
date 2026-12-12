---
name: scene-screenshotter
description: Capture source frames at relevant scene starts recorded in a video-analysis JSON file.
---

# Scene Screenshotter

Use the JSON produced by `video-analysis` to save a screenshot of every relevant scene start.
The analysis JSON is the source of truth; do not infer timestamps from the selected edit plan.

## Procedure

1. Read the analysis JSON. For every video, select every scene whose `keep_recommendation` is
   `"keep"`; these are the relevant scenes. Include all such scenes even if an editor later omits
   them from the final cut. A user may explicitly request a different selection.
2. Verify each selected scene has a valid source file and finite numeric timestamps satisfying
   `0 <= start_seconds < end_seconds <= duration_seconds`. Report invalid entries and stop rather
   than silently skipping them. If no scenes are relevant, report that no screenshots were
   created and do not claim a successful capture.
3. Use a new, unique run directory under `output/scene_screenshots/`, or a user-specified
   destination. When invoked by `video-workflow`, use the same run directory as its
   `scene-analysis.json`. Create one subfolder per unique `video_id`; use filesystem-safe names,
   keep a mapping if an ID must be escaped, and never overwrite existing files.
4. For each selected scene, in source order, extract one JPEG at its `start_seconds` from its
   original `source_path`. Number screenshots within each video and include the timestamp in the
   filename, for example `video_1/scene_001_1.000s.jpg`. Preserve separate screenshots even when
   two scenes share a timestamp.

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -i "input\source.mp4" -ss 1.000 -frames:v 1 -update 1 -q:v 2 "output\scene_screenshots\run-id\video_1\scene_001_1.000s.jpg"
   ```

   Substitute the exact JSON source path, scene start, and destination. The extracted image is
   the first decodable frame at or after the requested timestamp; the actual frame time depends
   on the source frame spacing. Do not silently substitute a later time to avoid an obscured or
   black frame.
5. Check every FFmpeg exit status and verify that every selected scene produced a nonempty image.
   Stop and report failed or missing captures; do not report an incomplete set as successful.
   Keep the JSON and screenshots, and report their paths and the screenshot count. If a timestamp
   was marked approximate in the JSON, report that the screenshot reflects that uncertainty.
