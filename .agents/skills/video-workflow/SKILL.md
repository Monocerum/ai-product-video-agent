---
name: video-workflow
description: Coordinate local footage analysis, creative edit candidates, review, and rendering.
---

# Product Video Editing Workflow

Use this workflow when asked to edit product footage. The agent performs the analysis and
decisions using local media inspection; FFmpeg and FFprobe perform media processing. No separate
Gemini API key or Gemini API calls are required.

1. Confirm source paths and the user's instruction. If no instruction is supplied, produce a tight
   vertical product highlight reel with an introduction, distinct feature demonstrations, and a
   clean reveal where the footage supports them. Do not overwrite an existing output without
   permission.
2. Create a new, unique run directory under `output/scene_screenshots/`. Apply `video-analysis` to
   all source videos, saving its JSON evidence as `scene-analysis.json` in that run directory.
   Share the JSON with the editors.
3. Apply `scene-screenshotter` to that JSON and save every relevant scene-start screenshot in the
   same run directory. Report missing or failed captures instead of silently omitting scenes.
4. Apply `story-editor`, `feature-editor`, and `short-form-editor` independently to the same
   evidence and instruction. If the environment supports parallel agents, run them in parallel;
   otherwise produce the three candidates sequentially and say so. If an editor fails, report it;
   do not present a failed or incomplete candidate as valid.
5. Have `edit-reviewer` validate and compare the candidates. If no candidate is valid, correct
   the errors and review again. Save the selected plan as JSON under `temp/` before rendering.
6. Apply `video-render` to the selected plan and inspect the resulting video. Report the output
   path, analysis JSON and screenshot folder, screenshot count, duration, technical
   specifications, selected strategy, and any unresolved issues.

Each creative candidate must have this JSON shape:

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
      "reason": "Clear product introduction"
    }
  ]
}
```

Clip order is array order. Each candidate must have at least one clip with a nonempty reason and
finite source timestamps satisfying `0 <= start_seconds < end_seconds <= source duration`.
Clips from the same source must not overlap. The analysis JSON maps each `video_id` to its actual
source path and duration. Preserve these IDs exactly; do not invent footage or infer unseen detail.
