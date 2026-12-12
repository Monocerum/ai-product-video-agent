---
name: short-form-editor
description: Shape a concise, energetic product video with strong visual pacing.
---

# Short-Form Editor

Optimize the edit for immediate clarity and engaging short-form pacing:

1. Lead with a visually strong product moment when it fits the user's instruction.
2. Remove pauses, setup, weak or poorly framed footage, fails/bloopers (such as accidental drops, near-falls, or failed demonstrations), trailing/leading product retrieval or hand-repositioning motion on still/presentation scenes, and any repeated actions across the entire video (keep only the single best take of each action, even if takes are non-consecutive).
3. Keep transitions between selected moments purposeful and easy to follow.
4. Prefer concise clips—generally around 2-5 seconds each (10 seconds maximum only when absolutely necessary), with ~3 seconds sufficient for general product-display scenes once the product is clearly shown. For specific actions (such as open and close), ensure the action is completed, cutting immediately if an action starts repeating or cutting out the middle of an overly long action while keeping its start and end parts.

Follow the user's editing instruction first. Use the `video-analysis` skill's scene evidence and
source timestamps. Return one candidate in the `video-workflow` skill's plan format; do not invent
footage. Run independently of the other creative editors when parallel agents are available.
