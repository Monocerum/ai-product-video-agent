---
name: video-analysis
description: Analyze local product footage visually and produce timestamped evidence for edit planning.
---

# Video Analysis

Analyze each source locally using the agent's available video or image viewing capabilities and
FFmpeg/FFprobe. Do not call a video-analysis API or infer visual content from metadata.

## Procedure

1. Verify every input exists. Run `ffprobe -v error -show_format -show_streams -of json
   "input\source.mp4"` and record duration, video dimensions, frame rate, rotation, and whether an
   audio stream exists. Report unreadable files, absent video streams, and missing tools explicitly.
2. Inspect the complete footage visually. If native video viewing is unavailable, extract a
   timestamped contact sheet or individual frames with FFmpeg and inspect the resulting images
   using the agent's image-viewing tool. Start with samples spaced no more than one second apart;
   examine additional frames around actions and transitions. Use smaller intervals where necessary
   to determine a usable action boundary.
3. If images or video cannot actually be inspected, stop and explain the limitation. Sparse stills
   cannot establish a precise boundary: mark uncertain timestamps as approximate and inspect
   additional frames or request user help instead of claiming frame accuracy.
4. Divide the footage into chronological action beats, splitting on meaningful action, framing,
   visibility, or setup changes. Record the start and end in source seconds and describe visible
   product actions and image quality. Mark in-frame status, highlights, repeated takes, and
   keep/discard recommendations; compare repeated actions across the whole footage, not only
   adjacent scenes. Keep kept beats concise—generally around 2-5 seconds each (and at most 10
   seconds only when absolutely necessary), with ~3 seconds sufficient for general product-display
   or viewing scenes once the product is clearly shown. For specific actions (such as open and
   close), ensure the action is completed: if an action starts repeating within a take (e.g., doing
   the same open/close motion again), split and cut the repeat immediately, and if a single
   continuous action is too long, split out the middle as discardable while keeping the start and
   end beats so the full action completes.
5. Keep the clearest take of each action when possible, and distinguish valuable introductions,
   feature demonstrations, tabletop actions, and post-action reveals from setup, blocked views,
   off-screen camera movement, and dead air. Mark fails, bloopers, accidental drops, near-falls
   (such as a product tipping over and being caught), or failed demonstrations as discardable. When a still or presentation scene is preceded or
   followed by the product being retrieved, picked up, set down, or re-gripped/repositioned for the
   next shot, split that retrieval or repositioning motion into its own discardable beat (inspecting
   sub-second frames around the boundary) so the kept beat covers only the steady hold or intended
   action. Do not invent missing product features.
6. Save a JSON analysis file and give its path to the creative editors. When invoked by
   `video-workflow`, use its unique `output/scene_screenshots/<run-id>/scene-analysis.json` path;
   otherwise use a user-specified path or a new file under `temp/`. Do not overwrite an existing
   file without permission. Use this shape, one entry per input, with actual values:

   ```json
   {
     "videos": [
       {
         "video_id": "video_1",
         "source_path": "input/source.mp4",
         "duration_seconds": 30.0,
         "width": 1080,
         "height": 1920,
         "fps": 30.0,
         "rotation_degrees": 0,
         "has_audio": true,
         "product_summary": "Visible product description",
         "scenes": [
           {
             "start_seconds": 1.0,
             "end_seconds": 4.0,
             "action": "Visible action",
             "camera_angle": "close-up",
             "visual_quality": "clear",
             "product_in_frame": true,
             "is_duplicate_take": false,
             "is_highlight": true,
             "keep_recommendation": "keep",
             "reason": "Clear demonstration",
             "timestamp_confidence": "approximate"
           }
         ]
       }
     ]
   }
   ```

Use unique video IDs. Source paths and timestamps must refer to the original files. Do not send
footage to external services unless the user explicitly authorizes it.
