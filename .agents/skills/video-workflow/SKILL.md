---
name: video-workflow
description: Analyze local product footage, plan and review an edit, render the finished video, and record its final plan, scene analysis, and scene screenshots.
---

# Product Video Editing Workflow

## Summary

You are a video editing agent. Turn source footage into one final video of its significant clips:

1. Use FFmpeg to divide each source video into individual frames saved as photos, preserving their
   source timestamps. Analyze and describe every photo in sequence to identify actions, product
   parts, important views, and failed takes.
2. Record the analysis and capture screenshots of the selected source scenes. Have the independent
   reviewer compare every photo description and the scene analysis with the photos.
3. Develop three edit plans, keeping significant complete actions and views while excluding fails.
   Keep every clip in its original source order. Have the reviewer review the plans.
4. Render the selected clips in that order into one video, record its scenes and screenshots, and
   have the reviewer review the finished video. Correct findings and report the deliverables.

Use this skill when asked to edit product footage. The main agent performs visual analysis,
creative planning, candidate selection, rendering, and the final scene record (final video
analysis and screenshots). At the checkpoints below, a separate agent uses `video-review` to
independently review the work. Use local media inspection and FFmpeg/FFprobe; no separate Gemini
API key or API calls are required. Do not send footage to external services unless the user
explicitly authorizes it.

At each checkpoint, provide the reviewer with the user's instruction, relevant source paths,
current artifacts, the checkpoint to review, the review file path (for example
`temp/<run-id>_review.md`), and the results log path (for example
`output/review_results/<run-id>_review_results.json`). Resolve reported failures, then request a
new independent review of the affected work before continuing. If independent review is
unavailable or a required check cannot be verified, report the limitation and do not claim that
checkpoint passed. Do not substitute the main agent's own review for an independent review.

## 1. Prepare and analyze

1. Use the supplied source paths and instruction. If no instruction is supplied, produce a tight
   vertical product highlight reel with an introduction, distinct feature demonstrations, and a
   clean reveal where the footage supports them. Do not overwrite existing files without permission.
   For multiple sources, use their supplied order as the sequence of videos; if their order is
   unclear, ask the user. Record this order in the `videos` array of the analysis JSON.
2. Create a unique run directory under `output/scene_screenshots/`. Use
   `ffprobe -v error -show_format -show_streams -of json "input\source.mp4"` to record each
   source's duration, dimensions, frame rate, rotation, and audio presence. Record
   `rotation_degrees` in the analysis JSON and whether the source appears landscape or portrait
   when displayed. Do not use `-noautorotate` anywhere in the workflow.
3. **Extract every source frame as a photo.** Create a per-video folder under
   `temp/<run-id>/frames/` and use FFmpeg without dropping or duplicating frames, for example:

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -i "input\source.mp4" -map 0:v:0 -fps_mode passthrough -start_number 0 -q:v 2 "temp\run-id\frames\video_1\frame_%08d.jpg"
   ```

   Save a per-video manifest alongside the photos mapping each numbered photo to its original
   presentation timestamp and source-relative seconds. Obtain presentation timestamps with
   FFprobe, for example:

   ```powershell
   ffprobe -v error -select_streams v:0 -show_frames -show_entries frame=best_effort_timestamp_time:format=start_time -of json "input\source.mp4"
   ```

   Map frames in presentation order, accounting for the source timeline's start time; do not
   calculate timestamps from frame number and nominal FPS, since frame timing may vary. Retain the
   photos and manifest for review. If extraction or a reliable timestamp mapping fails, report
   the error and stop rather than inventing times. Save `frames.json` in the photo folder using
   this shape, with one entry per photo in presentation order and actual timestamp values:

   ```json
   {
     "video_id": "video_1",
     "source_start_time_seconds": 0.0,
     "frames": [
       {
         "photo": "frame_00000000.jpg",
         "presentation_timestamp_seconds": 0.0,
         "source_seconds": 0.0,
         "description": "Visible product and component state in this photo"
       }
     ]
   }
   ```

   `photo` is relative to the manifest folder. `source_seconds` is the timestamp relative to the
   source timeline's start, suitable for the source clip bounds used in the plan. Initially the
   description may be `null`; populate it by inspecting the photo in the next step.
4. Analyze the saved photos in source order, frame by frame, using the manifest to identify source
   times. For every photo, save a nonempty `description` in its `frames.json` entry describing
   what is actually visible at that timestamp, including relevant product parts, their state, and
   notable background details or obstructions. Describe an empty or obscured frame honestly;
   distinguish observed state from motion inferred using neighboring photos. Similar consecutive
   frames may have similar descriptions, but each photo must be inspected. Inspect all visible
   components, including the background, and follow motion across consecutive photos to identify
   brief failures and action boundaries. The photos are the evidence for the scene analysis; do
   not substitute sparse samples, metadata, or uninspected images. If a photo cannot actually be
   inspected or an action or timestamp remains uncertain, report the limitation and inspect
   further or request user help rather than guessing.
5. Divide the footage into chronological action beats, splitting on meaningful action, framing,
   visibility, or setup changes. Record source start and end times, visible product actions, image
   quality, in-frame status, highlights, repeated takes, and keep/discard recommendations. Compare
   repeated actions across the whole footage, not only adjacent scenes.

   Build a source-grounded inventory for each video in the analysis JSON:
   - Assign stable component IDs to visibly distinct parts (for example, two different lids, the
     bottle top, and the bottle bottom). Record distinguishing visual evidence; do not identify
     them only as left/right or first/second if the product or camera moves. Track each physical
     part through changes in angle, including which lid is being manipulated.
   - Assign a unique action ID and take ID to each demonstrated action instance, recording its
     component IDs, visible start and end, and source ranges for the necessary beats. Identify
     related opening and closing as one complete sequence only when the footage supports it. A
     different take gets a different take ID even if it demonstrates the same feature.
   - Inventory significant introductions, distinct features, and complementary product views,
     including a clear view of both the top and the bottom when the footage shows them. Record
     source ranges and why each view matters. A different part or view is not a duplicate merely
     because it shows the same product.
   - Record each fail as an explicit discard interval with its source times, affected component,
     and visible evidence. Include accidental component movement such as a second lid snapping
     open, even when it occurs during an otherwise useful demonstration. Inspect the lead-in,
     moment, and aftermath closely enough to bound the entire unwanted event.

   Keep the clearest clean take of each action when possible; distinguish valuable product views
   and demonstrations from setup, blocked views, off-screen movement, and dead air. Mark fails,
   bloopers, accidental drops, near-falls, and failed demonstrations as discardable. If part
   identity, event intent, or boundaries cannot be established from the footage, record the
   uncertainty and inspect further or request user help; do not guess or invent features.
6. Keep kept beats generally around 2-5 seconds, at most 10 seconds only when absolutely
   necessary; around 3 seconds is enough for general product-display scenes once clearly shown.
   Show each intended action from its actual beginning through its actual end. When the source
   shows a related sequence such as opening and then closing a lid, retain both parts of that
   sequence on the same identified lid and in the same take; never use the closing of another
   lid as its ending. Do not invent a return movement that the source does not show. If an
   action runs too long, the middle may be discarded only when both retained beats belong to the
   same action and take, and their join preserves the visible state and reads naturally. Otherwise
   keep more of the action. Never trim its beginning or end mid-motion. If an action starts
   repeating, split and cut the repeat immediately. Split
   retrieval, pickup, set-down, or hand-repositioning motion around still or presentation scenes
   into separate discardable beats, inspecting sub-second frames around the boundary. Do not
   remove an intended lift, set-down, or other motion that is itself a significant demonstration.
   Clip-length guidance never takes priority over complete actions or significant product views.
7. Save evidence as `scene-analysis.json` in the run directory. Use unique video IDs, original
   source paths, and source timestamps.
   Include one entry per input using this shape with actual values:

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
         "components": [
           {"component_id": "lid_a", "description": "Visible identifying features"}
         ],
         "actions": [
           {
             "action_id": "action_1",
             "take_id": "take_1",
             "component_ids": ["lid_a"],
             "description": "The identified lid opens and closes",
             "start_seconds": 1.0,
             "end_seconds": 4.0
           }
         ],
         "significant_views": [
           {
             "view_id": "view_1",
             "component_ids": ["lid_a"],
             "description": "Clear view of the lid",
             "start_seconds": 1.0,
             "end_seconds": 2.0,
             "reason": "Shows a distinct product part"
           }
         ],
         "failure_intervals": [
           {
             "start_seconds": 6.0,
             "end_seconds": 6.5,
             "component_ids": ["lid_a"],
             "description": "Lid snaps open accidentally",
             "timestamp_confidence": "approximate"
           }
         ],
         "scenes": [
           {
             "start_seconds": 1.0,
             "end_seconds": 4.0,
             "action": "Visible action",
             "component_ids": ["lid_a"],
             "action_ids": ["action_1"],
             "take_id": "take_1",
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

   Use empty arrays where no components, actions, views, or failures apply; use `null` for a
   scene's `take_id` when it is not part of an action take. IDs must be unique within each video;
   scene and plan references identify them together with their `video_id`. Record approximate
   boundaries as such, including for failure intervals. Never mark an uncertain failure interval
   safe merely because its exact boundary is unknown.
8. **Capture source screenshots.** Read `scene-analysis.json` and select every scene marked
   `"keep"`. In the run directory, create a `source_screenshots/` folder with
   one filesystem-safe subfolder per `video_id`. For each selected scene in source order, extract
   one JPEG at its `start_seconds`, numbering screenshots per video and including the timestamp in
   the filename:

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -i "input\source.mp4" -ss 1.000 -frames:v 1 -update 1 -q:v 2 "output\scene_screenshots\run-id\source_screenshots\video_1\scene_001_1.000s.jpg"
   ```

   Never overwrite existing files. Report capture failures and do not silently substitute a
   different time for an obscured or black frame. Report uncertainty when a scene's timestamp is
   marked approximate.
9. Request the analysis checkpoint from a separate `video-review` agent, providing
   `scene-analysis.json`, the frame photos and manifests, and the `source_screenshots/` folder.
   The reviewer must compare each photo with its own manifest description, as well as review the
   full scene analysis. Correct any mismatches and obtain a passing review before developing edit
   candidates.

## 2. Develop and review edit candidates

Using the same analysis and user instruction, independently develop three candidates sequentially,
without delegating. Follow the user's instruction first and use only visible evidence and original
source timestamps. If a candidate cannot be completed, report the failure; do not present it as
valid. Consider these distinct perspectives:

- **Story** (`story-editor`): use a concise, well-framed introduction and a clean reveal or
  satisfying closing beat when available in their original order.
- **Features** (`feature-editor`): cover the strongest distinct product features and demonstrations,
  favoring clear framing and visible evidence over unsupported claims.
- **Short form** (`short-form-editor`): remove weak footage and pauses, and make transitions
  purposeful and easy to follow without changing the source order.

**Source order is mandatory for every candidate and the final video.** Within each source, clips
must appear in ascending timestamp order, with each clip starting at or after the previous clip's
end. For multiple sources, use the order recorded in the analysis `videos` array and finish one
source before moving to the next; never return to an earlier source. Do not reorder clips to make
an introduction, reveal, or stronger opening. If another instruction conflicts with source order,
report the conflict and request direction rather than silently reordering.

For all candidates, include **all significant scenes** from the analysis (such as the product
introduction at the beginning, every distinct feature demonstration, complementary top and bottom
views, and the closing reveal when available in the footage), keeping only the clearest clean take
of each distinct action across the entire video, including non-consecutive repeats. Cross-check
every significant view and action in the analysis inventory against every candidate; a view of one
part does not replace a different part. Cut immediately when an action repeats within a clip. Remove
setup, dead air, off-screen movement, weak framing, fails/bloopers, and leading or trailing
retrieval, pickup, or hand-repositioning on still/presentation scenes. Keep clips generally around
2-5 seconds, at most 10 seconds only when absolutely necessary; around 3 seconds is enough for
general product displays. Complete specific actions, cutting out the middle if needed.

When a long action is shortened by cutting its middle, represent it as **two consecutive clips**
from the same source, action ID, take ID, and physical component in the plan, with no other clip
between them. The first clip holds the start of the action, the second holds the end, and the
reasons say so. The two clips must not overlap. Verify the source footage on both sides of the
join and check that the end result still reads as one complete action, for example:

```json
[
  { "video_id": "video_1", "start_seconds": 5.0, "end_seconds": 7.0, "component_ids": ["lid_a"], "action_ids": ["action_1"], "take_id": "take_1", "reason": "Lid A opening: start of action" },
  { "video_id": "video_1", "start_seconds": 11.0, "end_seconds": 13.0, "component_ids": ["lid_a"], "action_ids": ["action_1"], "take_id": "take_1", "reason": "Lid A closing: end of action" }
]
```

Reject a candidate that shows only one half of an action, substitutes a different component or
take, or cuts an action off mid-motion. Reject any clip intersecting a failure interval, including
an accidental movement of another component in the background. Inspect the entire selected source
range and its cut boundaries, not just its start frame. Trim around the entire failure only if
the remaining footage is clean, complete, and coherent; otherwise use a clean take. If no clean,
complete take or required view exists, report the limitation and request user direction instead
of including a fail, inventing an ending, or silently omitting the affected content.

Each candidate must have this JSON shape:

```json
{
  "candidate_id": "story-editor",
  "instruction": "User instruction",
  "editing_strategy": "Brief strategy",
  "clips": [
    {
      "video_id": "video_1",
      "start_seconds": 1.0,
      "end_seconds": 4.0,
      "component_ids": ["lid_a"],
      "action_ids": ["action_1"],
      "take_id": "take_1",
      "reason": "Clear product introduction"
    }
  ]
}
```

Clip order is array order and must follow the mandatory source order above. Each candidate must
have at least one clip. Before comparing, verify each clip references an analyzed source, has a
nonempty reason and finite numeric timestamps satisfying
`0 <= start_seconds < end_seconds <= source duration`, and does not overlap another clip from
that source. Reject out-of-order clips or sources. Preserve analysis video IDs exactly. Reject
invalid candidates and explain the errors. Validate each component, action, and take reference
against the analysis and source, and verify each significant view is covered. Use empty arrays
and a null take ID when no action applies. If none are valid, correct the candidates and review
again.

Reject candidates that omit required significant scenes, contain failures, or leave actions
incomplete. Compare remaining candidates on instruction fit, visual evidence, **complete coverage
of all significant scenes** (including the product introduction, distinct feature demonstrations,
and closing reveal when available), narrative flow, and pacing. Penalize duplicates, setup, dead
air, weak framing, retained
retrieval/repositioning, and overly long clips with uncut middle holds. Select exactly one supplied
candidate ID and give a brief rationale. Do not invent IDs or timestamps, change a plan during
selection, or merge plans. Save the selected validated plan as JSON under `temp/` before rendering.

Request the planning checkpoint from a separate `video-review` agent, providing the candidates,
selection rationale, and saved plan. Address its findings and obtain a passing review before
rendering. If a candidate must change, validate and compare the candidates again and save the
resulting selection before requesting another review.

**Store the approved plan.** Once the planning checkpoint passes, copy the saved plan into the run
directory as `selected-plan.json`, with its content unchanged. If a later correction changes the
plan, move the previous copy to `superseded/selected-plan_v<N>.json` inside the run directory
instead of deleting or overwriting it, then write the new approved plan as `selected-plan.json`
after it passes review again. The `selected-plan.json` left in the run directory at the end must
be the exact plan that produced the final video.

## 3. Render

Render only the selected validated plan, in its source order. Do not overwrite existing user
files without permission.

1. Use each clip's source and audio-stream information from the analysis. Use the user's requested output
   specifications, or default to a 1080x1920 vertical MP4, 30 fps, H.264 video, and AAC audio.
   Never use `-noautorotate`. FFmpeg applies a source's rotation automatically while transcoding,
   so each normalized clip should come out upright with no rotation tag. If any source has a
   nonzero rotation,    ensure the clip is upright and carries no rotation side data. If a tag survives, apply the
   rotation explicitly with a `transpose` filter and strip
   the tag with `-metadata:s:v:0 rotate=0`.
2. Create a new, unique working directory under `temp/` for normalized clips and use numbered
   filenames in plan order. For each clip, set `START` to its source start time and `DURATION` to
   `end_seconds - start_seconds`. Transcode using the appropriate command with actual paths and
   numeric values. Input seeking with `-ss` before `-i` is accurate during transcoding.

   Source with audio:

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -ss START -i "input\source.mp4" -t DURATION -map 0:v:0 -map 0:a:0 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p" -af "aresample=48000,apad" -c:v libx264 -c:a aac -ar 48000 -ac 2 "temp\work\clip_0001.mp4"
   ```

   Source without audio:

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -ss START -i "input\source.mp4" -f lavfi -i "anullsrc=r=48000:cl=stereo" -t DURATION -map 0:v:0 -map 1:a:0 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p" -c:v libx264 -c:a aac -ar 48000 -ac 2 "temp\work\clip_0001.mp4"
   ```

   Adapt dimensions and frame rate to requested specifications. The example uses center crop:
   check it preserves all significant product parts and actions throughout each clip. If it would
   cut off important content, adjust framing or use aspect-ratio-preserving scale and padding to
   retain it while meeting the requested output dimensions. Stop on any FFmpeg error or missing
   clip; never concatenate partial results.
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
## 4. Record the final video's scenes

The scene record describes the **rendered video**, not the source footage.

1. Create `final-video-analysis.json` in the run directory. For each clip in the selected plan,
   in plan order, compute `output_start_seconds` as the sum of the durations of all earlier clips
   and `output_end_seconds` as `output_start_seconds + (end_seconds - start_seconds)`. Inspect the
   rendered video to record what is visible and the observed cut points. If they differ by more
   than normal frame rounding, record the observed times and mark them approximate. Use this shape
   with actual values:

   ```json
   {
     "run_id": "run-id",
     "output_path": "output/final.mp4",
     "selected_plan_path": "output/scene_screenshots/run-id/selected-plan.json",
     "candidate_id": "story-editor",
     "duration_seconds": 12.0,
     "width": 1080,
     "height": 1920,
     "fps": 30.0,
     "has_audio": true,
     "scenes": [
       {
         "scene_number": 1,
         "output_start_seconds": 0.0,
         "output_end_seconds": 3.0,
         "video_id": "video_1",
         "source_start_seconds": 1.0,
         "source_end_seconds": 4.0,
         "component_ids": ["lid_a"],
         "action_ids": ["action_1"],
         "take_id": "take_1",
         "plan_reason": "Clear product introduction",
         "observed_action": "What is actually visible in the rendered video",
         "product_in_frame": true,
         "timestamp_confidence": "approximate",
         "screenshot": "final_video/scene_001_0.000s.jpg"
       }
     ]
   }
   ```

   `observed_action` must come from inspecting the render, not copied from the plan. Copy the
   component, action, and take references from the plan and verify them against the render. The
   scene count must equal the number of plan clips.
2. Create a `final_video/` subfolder in the run directory. For each scene in order, extract one
   JPEG from the **rendered video** at its `output_start_seconds`, numbering screenshots and
   including the timestamp in the filename:

   ```powershell
   ffmpeg -hide_banner -loglevel error -n -ss 3.000 -i "output\final.mp4" -frames:v 1 -update 1 -q:v 2 "output\scene_screenshots\run-id\final_video\scene_002_3.000s.jpg"
   ```

   Substitute the exact path, scene start, and destination. The image is the first decodable
   frame at or after the requested time, so it may differ from the cut by about one frame; do not
   silently substitute a different time. Report failed or missing captures; do not report an
   incomplete set as successful.
3. Request the final-output checkpoint from a separate `video-review` agent, providing the
   analysis, `selected-plan.json`, `final-video-analysis.json`, the `final_video/` screenshots,
   the rendered video, and earlier review findings. Address its findings and obtain a passing
   review before reporting the edit as independently reviewed.
4. If a correction changes the analysis or plan, repeat the affected checkpoints before rendering
   again. If a correction changes the rendered video, respect the no-overwrite rule: write the
   corrected output under a new name, and regenerate `final-video-analysis.json` and the
   screenshots in a new folder such as `final_video_v2/`, leaving the earlier set in place and
   noting it as superseded.
5. Report the output path, the run directory, frame photo and manifest locations,
   `scene-analysis.json`, `selected-plan.json`,
   `final-video-analysis.json`, the `final_video/` folder and screenshot count, duration,
   technical specifications, selected strategy and rationale, the review file and results log
   paths, review results, and any unresolved issues.