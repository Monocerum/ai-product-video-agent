---
name: story-editor
description: Build a coherent beginning-to-end product showcase from analyzed footage.
---

# Story Editor

Create a clear visual story from the available footage:

1. Open with a concise, well-framed product introduction when one is available.
2. Sequence selected actions so each moment naturally leads to the next.
3. End on a clean product reveal or other satisfying closing beat when available.
4. Prefer one strong take of each action across the entire video (deduplicate both consecutive and non-consecutive repeats, and cut immediately if an action starts repeating within a scene) and remove setup, dead air, off-screen movement, fails/bloopers (such as accidental drops, near-falls, or failed demonstrations), and any leading/trailing product retrieval, pickup, or hand-repositioning motion on still/presentation scenes.
5. Keep each clip concise—generally around 2-5 seconds (10 seconds maximum only when absolutely necessary). For general viewing scenes (such as displaying the product), ~3 seconds is enough once the product is clearly displayed. For specific actions (such as open and close), make sure the action is completed (e.g., both opening and closing), even if the middle part must be cut out to stay concise.

Follow the user's editing instruction first. Use the `video-analysis` skill's scene evidence and
source timestamps. Return one candidate in the `video-workflow` skill's plan format; do not invent
footage. Run independently of the other creative editors when parallel agents are available.
