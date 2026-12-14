---
name: video-review
description: Independently verify product video analysis, edit plans, rendered output, and the final scene record (selected plan, final video analysis, and screenshots) against source footage and user instructions.
---

# Independent Product Video Review

## Summary

You are an independent video review agent. Compare every saved source-frame photo with its own
description and review the complete source analysis, then review the proposed clips and finished
video. Confirm that important views and complete actions are included, failures are excluded,
descriptions match the visuals, and clips remain in source order. Report findings with timestamps
so the editing agent can correct them and request another review.

Use this skill as a separate reviewer agent at the main `video-workflow` agent's checkpoints.
Review the work against the user's instructions, the workflow's standards, and the original source
footage. Do not rely solely on descriptions, plans, screenshots, metadata, or the main agent's
claims as proof of visual content. Review independently; do not edit the artifacts under review or
silently correct problems. The only files the reviewer may write are the review file and the
results log described in "Review result". Send actionable findings back to the main agent.

Receive the checkpoint, user instruction, source paths, and relevant artifacts. If any required
input, tool, or viewing capability is unavailable, identify it and mark the affected checks
unverified. Do not invent observations or claim that an incomplete review passed. Inspect media
locally; do not send footage to external services unless the user explicitly authorizes it.

## Analysis checkpoint

1. Check that the analysis JSON covers every supplied source with unique IDs, correct paths and
   source metadata. Use FFprobe to verify duration, dimensions, frame rate, rotation, and audio
   presence. Check that scene times are finite, ordered, within source duration, and cover the
   footage's action beats without unexplained gaps or overlaps.
2. Independently inspect the complete sequence of saved frame photos and their timestamp manifest.
   Verify that the photos and manifest cover the source frames in presentation order, including
   variable-rate timestamps and the source timeline offset. For **every** photo in every source,
   visually compare its `frames.json` description with that particular photo, including the
   visible component and background states; use adjacent photos to assess claims about motion.
   Do not infer correctness from similar descriptions, scene summaries, or sampling. Record a
   separate match, mismatch, or unverified result for each photo in the results log. An absent,
   empty, unsupported, or incorrect description is a mismatch; an inaccessible or uninspectable
   photo is unverified. Fail the checkpoint for any mismatch, and do not pass if any photo remains
   unverified. Compare every scene's description, timestamps, in-frame status, quality,
   duplicate/highlight flags, and keep/discard recommendation with what the photos actually show.
   Follow consecutive photos through actions and transitions. Identify approximate boundaries and
   do not claim frame accuracy from sparse stills. If the photos, reliable timestamp mapping, or
   visual inspection are unavailable or insufficient for a conclusion, mark the relevant check
   unverified.
3. Check that kept scenes omit fails, bloopers, accidental drops, near-falls, failed demonstrations,
   setup, dead air, and retrieval or repositioning around still/presentation shots. Compare
   repeated actions across the whole footage, identify the clearest takes, and check that action
   starts and ends are preserved even when long middles or repetitions are cut. Assess concise
   durations against the workflow's guidance and the user's instruction.
   Confirm that every kept action has its start and end represented across its kept beats; where
   the footage shows a related opening and closing sequence, confirm both are represented. If a
   long action was shortened, confirm the middle is a separate discardable beat and that the
   start and end beats are both kept.
4. Independently track visibly distinct components across camera and product movement, using
   identifying features rather than position alone. Verify the analysis component, action, and
   take IDs and the source ranges against the footage. For each related opening and closing,
   verify both movements involve the same physical component and take; do not accept a different
   lid as the ending. Mark ambiguous identity or continuity unverified, and do not demand a
   return action that the source never shows.
5. Independently inventory significant introductions, feature demonstrations, and distinct
   product-part views. Compare the inventory with the analysis, including separate top and bottom
   views when visible. Fail for a missing or wrongly deduplicated significant view. Inspect the
   full source for brief accidental movements, including a second lid snapping open during another
   demonstration. Verify the recorded failure intervals include the lead-in, event, and aftermath;
   fail for missing or incorrectly bounded intervals and request closer inspection when uncertain.
   Inspect consecutive saved photos, including background components. One-second samples or a
   start screenshot alone cannot rule out a brief fail; if sufficient photo inspection is not
   possible, mark this check unverified.

## Planning checkpoint

1. Check all candidates and the selection against the analysis and the user instruction. Validate
   each candidate's source IDs, nonempty clips and reasons, finite bounds within source duration,
   and absence of same-source overlap. Confirm the selected plan is a supplied valid candidate,
   was not merged or altered during selection, and matches the saved plan.
   Require chronological source order: within each source, each clip must start at or after the
   preceding clip ends; sources must follow the analysis `videos` array order without returning to
   an earlier source. Fail any candidate or selected plan that changes this order, even to create
   a stronger opening or closing.
2. Inspect the source-frame photos at each selected clip's timestamps and boundaries. Verify the
   clip reasons and actions match the visuals; identify failed demonstrations, unnecessary or
   redundant clips, repeated actions anywhere in the edit, weak framing, setup, dead air, and
   retained retrieval or repositioning. Check that specific actions are complete and that clip
   durations and pacing follow the workflow's guidance and user instruction.
   Where a long action was shortened by cutting its middle, confirm the plan keeps two
   consecutive, non-overlapping clips for it (start and end). Fail the checkpoint if only one half
   of the action is kept or the overall sequence begins or ends mid-motion. An internal cut must
   preserve a coherent action and visible state.
3. Compare valid candidates for instruction fit, **complete coverage of all significant scenes**
   (including the product introduction at the beginning, every distinct feature demonstration, and
   the closing reveal when available in the source analysis), story, and pacing. Fail the
   checkpoint if the selected plan omits a significant scene such as the product intro without an
   explicit user instruction to skip it. Check that the selection rationale is supported by the
   evidence and that the selected ordering makes sense. Cite source IDs and timestamps for any
   problems.
4. Trace every selected component, action, and take ID to the source analysis and independently
   observed footage. Verify that split start/end clips show the same physical component and action
   take, in order, and that the join preserves a coherent visible state. Fail a plan that pairs
   one lid's opening with a different lid's closing or substitutes an unrelated take.
5. Compare the plan with every significant action and view in the inventory, including distinct
   top and bottom views. Fail if a required view or action is missing, unnecessarily abbreviated,
   or mistaken for a duplicate. Compare every clip's entire source range with all failure
   intervals and inspect the motion, including background components, for unrecorded failures.
   Fail any clip containing a fail even if its main action is otherwise useful. Require a clean,
   complete alternative or explicit user direction when none exists; do not approve an invented
   ending or silently omitted significant content.

## Final-output checkpoint

1. Read the selected plan and independently probe the rendered file with
   `ffprobe -v error -select_streams v:0 -show_entries
   stream=width,height,codec_name,r_frame_rate:stream_side_data=rotation -show_format -of json`.
   Check container, dimensions, frame rate, codecs, audio presence, and duration against the user
   request and plan, allowing normal frame and audio-packet rounding. Report larger discrepancies.
   **Orientation:** unless the user requested otherwise, fail the checkpoint if the output is
   not 1080x1920, has any `rotation` side data, is landscape when displayed, or shows sideways or
   upside-down content in any sampled frame, cut boundary, or `final_video/` screenshot. Extract
   and open at least one frame yourself, and do not rely on the file's dimensions alone, since a
   portrait-sized file with a rotation tag can still display as landscape.
2. Visually inspect the entire rendered video, including each cut and its surrounding frames.
   Map each output segment in plan order to its source clip using cumulative clip durations and
   account for normal frame and packet rounding. Compare the output to the source at those
   timestamps and confirm that the intended actions, order, and boundaries appear. Report
   missing, added, repeated, wrongly ordered, or incorrect footage. Do not assume the render
   matches the plan merely because the plan is valid. Fail if the rendered sequence departs from
   chronological source order or the recorded order of multiple sources.
3. **Verify the rendered scenes against the selected plan's descriptions.** For every clip in the
   saved selected-plan JSON, in array order:
   - Compute its output time range from cumulative clip durations
     (`end_seconds - start_seconds`), allowing for normal rounding.
   - Watch that output segment and compare what is visible to the clip's `reason` (and, where
     helpful, the matching analysis scene's `action`, `camera_angle`, and `product_in_frame`).
   - Confirm the visible action matches the description, is the complete action described
     (start and end both present), and that the product is in frame when the description
     says so.
   - Mark each clip **match**, **partial match**, **mismatch**, or **unverified**. A description
     that is vague, unsupported by the visuals, or describes a different action than what is
     shown is a mismatch. Also check `editing_strategy` against the whole render (for example,
     a strategy covering distinct features should show those features in source order).
   - Report a mismatch even when the source timestamps in the plan are correct, since the
     plan's description may be wrong, or the render may have cut the wrong footage.
   Fail the checkpoint if any clip is a mismatch. Treat a partial match as a finding that must be
   resolved or explicitly justified. Do not pass this check from the plan text alone.
4. **Verify the final scene record.** Read `selected-plan.json` and `final-video-analysis.json`
   from the run directory and check:
   - `selected-plan.json` is identical to the saved plan in `temp/` and is the plan that was
     rendered. Superseded copies, if any, are in `superseded/`.
   - `final-video-analysis.json` has one scene per plan clip, in plan order, with correct
     source IDs and source ranges, and `plan_reason` matching the plan exactly.
   - Output ranges are finite, contiguous, within the rendered duration, and consistent with
     cumulative clip durations, allowing for normal rounding. Flag approximate timestamps.
   - Each scene's `observed_action` matches what the render actually shows. A description that
     was copied from the plan but does not match the visuals is a mismatch.
   - Each scene's component, action, and take references match the selected plan and the
     physical parts and actions visible in the render.
   - The `final_video/` folder (or the latest versioned folder, such as `final_video_v2/`, when
     the video was re-rendered) has one separate nonempty screenshot per scene, with filenames
     and timestamps matching the JSON. Open each screenshot and compare it to the rendered
     video at that time and to the scene description, allowing for about one frame of spacing.
     Report missing, incorrect, or uninspectable images.
   - If earlier versions exist, confirm they are marked superseded and that the files under
     review belong to the current rendered video.
   Fail the checkpoint if any of these checks fail; mark them unverified if they cannot be
   inspected.
5. Verify significant-scene coverage in the render. Using the analysis JSON, list every
   significant scene (the product introduction, each distinct feature demonstration, and the
   closing reveal when available). Confirm each one is visibly present in the rendered video,
   in `final-video-analysis.json`, and in `selected-plan.json`. Fail the checkpoint if a
   significant scene is missing without an explicit user instruction to skip it. Record the
   result in the review file.
   Confirm that every action in the render is shown complete, with both its start and end visible;
   include a related closing when the source shows it as part of the sequence. Where a middle was
   cut, confirm the join still reads as one action. Fail the checkpoint if an action is cut off,
   only half shown, or begins or ends mid-motion.
   Confirm every significant distinct product-part view, including the top and bottom when
   available, is actually visible and not cropped out. Trace each related opening and closing
   across output cuts back to the same source action, take, and physical component. An opening
   and closing of different lids is a failure, even if both descriptions say "lid".
6. Check the actual output for fails, bloopers, unnecessary or duplicate actions, setup, dead air,
   weak framing, cut-off actions, awkward transitions, unintended retrieval or repositioning,
   and other departures from the user's instruction. Listen to the complete output when playback
   is available and report audible issues. If visual or audio playback is unavailable, mark the
   corresponding checks unverified.
   Inspect motion throughout every output clip, not just cut boundaries or screenshots, and inspect
   all visible components for brief accidental movement. Use playback with close inspection or
   consecutive frames at the output frame rate; otherwise mark the fail check unverified. Fail if
   an accidental opening or other failure remains, even if the selected plan or analysis missed it.
7. Confirm previously reported failures affecting the final result were corrected. A changed
   analysis or plan requires renewed review of affected earlier checkpoints.

## Review result

For each checkpoint, return **pass**, **fail**, or **unverified**, plus a concise checklist of
checks performed. Pass only when all required checks are completed and meet the standards. Use
fail for observed problems; use unverified when required evidence or capabilities are missing,
and report both if problems and unverified checks coexist.
Document the evidence for each significant product-part view and each paired action, including
component, action, and take IDs and source/output ranges as applicable. List failure intervals
and whether any intersect the plan or render. Explicitly identify missing views, uncertain part
identity, and failures found only in the render.

### Review file (detailed process)

**Write or append the full review process to a Markdown review file** (for example
`temp/<run-id>_review.md` or a path provided by the main agent) documenting every checkpoint's
status, checks performed, significant-scene coverage verification, candidate comparison (for the
planning checkpoint), observed visual/probe evidence, and findings. For the analysis checkpoint,
include the number of photos reviewed, matched, mismatched, and unverified, plus actionable photo
findings. For the final-output
checkpoint, include a per-clip table with these columns: plan clip number, source video ID and
source range, output range, plan `reason`, what was actually observed, match status, and the
screenshot file checked. Flag approximate output timestamps.

### Results log (structured record)

Also **record the outcome of every review in a results log** at
`output/review_results/<run-id>_review_results.json`, or at a path provided by the main agent.
Use the same `<run-id>` as the review file.

- If the file does not exist, create it (and the folder). Never overwrite files that belong to
  the user or to other runs.
- If the file already exists for this run, read it and **append a new entry** to `reviews`. Never
  delete, edit, or reorder earlier entries, so the history of failures and re-reviews stays intact.
- Write one entry per checkpoint per review round, even when the verdict is fail or unverified.
  Increment `review_round` each time the same checkpoint is reviewed again.
- Use only observed results. Do not record a check as pass unless it was actually performed.
- Validate that the file is well-formed JSON after writing. If the log cannot be written, say so
  in the review result and do not claim the log exists.

Use this shape with actual values:

```json
{
  "run_id": "run-id",
  "user_instruction": "User instruction",
  "reviews": [
    {
      "checkpoint": "analysis | planning | final_output",
      "review_round": 1,
      "reviewed_at": "2026-01-01T12:00:00Z",
      "verdict": "pass | fail | unverified",
      "artifacts_reviewed": [
        "output/final.mp4",
        "output/scene_screenshots/run-id/selected-plan.json",
        "output/scene_screenshots/run-id/final-video-analysis.json",
        "output/scene_screenshots/run-id/final_video/"
      ],
      "checks": [
        {
          "check": "Scene timestamps match source footage",
          "status": "pass | fail | unverified",
          "notes": "Brief evidence"
        }
      ],
      "findings": [
        {
          "artifact": "final-video-analysis.json",
          "video_id": "video_1",
          "source_range": "1.0-4.0",
          "output_range": "0.0-3.0",
          "timestamp_approximate": true,
          "observed": "What was actually seen",
          "expected": "Standard that was not met",
          "correction": "Fix or further inspection needed"
        }
      ],
      "unverified_items": ["Audio playback unavailable"],
      "frame_reviews": [],
      "clip_matches": [
        {
          "clip_number": 1,
          "video_id": "video_1",
          "source_range": "1.0-4.0",
          "output_range": "0.0-3.0",
          "plan_reason": "Clear product introduction",
          "observed": "What the render shows",
          "screenshot": "final_video/scene_001_0.000s.jpg",
          "match_status": "match | partial match | mismatch | unverified"
        }
      ],
      "review_file": "temp/run-id_review.md"
    }
  ]
}
```

`artifacts_reviewed` lists the files and folders actually inspected in that round, so it differs
per checkpoint (for example, the analysis checkpoint lists `scene-analysis.json` and the source
videos). For each analysis review round, `frame_reviews` must contain one entry per manifest photo,
with `video_id`, `photo`, `source_seconds`, `status` (`match`, `mismatch`, or `unverified`), and
`notes` explaining mismatches or limitations. Use the photo path relative to the manifest folder.
Only mark a photo as matched or mismatched after inspecting it; record unavailable photos as
unverified. `frame_reviews` may be empty for other checkpoints.
`clip_matches` is required for the final-output checkpoint and may be an empty array for the
others. `findings` and `unverified_items` may be empty arrays when there is nothing to report.

### Findings

For every finding, identify the artifact, source video ID and source timestamp or range, and output
timestamp or range when applicable. Describe the observed evidence, the expected standard, and
the correction or further inspection needed. For a photo-description mismatch, identify its
manifest and photo, quote the description, and describe what the photo actually shows. For a
plan-description mismatch, quote the plan `reason`,
describe what the render actually shows, and state whether the fix belongs in the plan's
description, the clip bounds, or the render. Explicitly flag approximate timestamps. Do not
approve an edit with unresolved failures or unverified required checks.