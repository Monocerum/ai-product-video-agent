---
name: video-scene-trimming
description: Post-process Gemini scene-analysis.json by rechecking scenes, trimming the middle of >4s scenes to keep only their start and end when applicable, and deduplicating repeated actions across the video.
---

# Video Scene Recheck & >4s Middle-Trimming

Use this skill immediately after `video_analysis.py` returns `scene-analysis.json` and before sending the analysis/plan to `video-review-agent`.

## 1. Recheck Gemini analysis & strip setup

1. Inspect `segments` and `kept_segments` in `scene-analysis.json`.
2. Verify that blocked views, fails/bloopers, dead air, and setup segments are marked `keep: false` with the appropriate `discard_reason`.
3. **Eliminate lead-in/trailing setup inside kept clips:** For every kept scene, trim off any leading or trailing setup motion (such as picking up, lifting, rotating into frame, adjusting grip, or positioning the product in front of the camera before the demonstration begins). Adjust `start_sec` forward so the clip goes **directly to the action**, and end cleanly once the action completes.

## 2. Deduplicate across the full video

1. Compare kept actions across **all** windows (not just adjacent segments).
2. If the same distinct action appears multiple times, keep only the clearest, best-framed take (`keep: true`) and mark all other takes `keep: false` (`discard_reason: "repetitive"`). Never keep duplicate actions.

## 3. Trim ALL scenes 4 seconds or longer (`>= 4.0s`)

1. Keep scenes shorter than `4.0s` (`< 4.0s`) as-is.
2. For **all** remaining kept scenes where `end_sec - start_sec >= 4.0`:
   - If the action has a distinct **start** and **end** (e.g., opening and closing a lid, unscrewing and lifting off a lid, lifting and setting down), split the segment into:
     - **Start beat** (`keep: true`, typically `1.5–2.0s` capturing the beginning of the action)
     - **Middle beat** (`keep: false`, `discard_reason: "skippable"` / `"trimmed_middle"` — omitted from `kept_segments`)
     - **End beat** (`keep: true`, typically `1.5–2.0s` capturing the completion of the action)
   - Verify that the start and end beats belong to the **same physical component and take**, remain in strict chronological source order, and form a visually coherent join.
   - If a `>= 4.0s` static/display scene has no distinct start/end transition (e.g., a closing hero shot or single-angle base view), trim it cleanly to `< 4.0s` (e.g., `3.0–3.5s`) rather than splitting it.
2. Refresh `kept_segments` to contain only the final `keep: true` segments in chronological order, with zero duplicate actions.
