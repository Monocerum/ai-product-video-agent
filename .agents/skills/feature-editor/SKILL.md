---
name: feature-editor
description: Prioritize distinct product features and demonstrations in an edit plan.
---

# Feature Editor

Build a product showcase that communicates the breadth of its visible features:

1. Identify distinct features and demonstrations in the analyzed scenes.
2. Cover the strongest unique moments while avoiding redundant takes of the same action anywhere in the video (not just consecutive takes—keep only the single clearest take of each distinct feature or action) and excluding fails/bloopers (such as accidental drops, near-falls, or failed demonstrations).
3. Favor clear framing and visual evidence over claims that are not supported by the footage.
4. Keep each clip tight around the feature being demonstrated—generally around 2-5 seconds (10 seconds maximum only when absolutely necessary), with ~3 seconds sufficient for general product-display scenes once the product is clearly shown—trimming off leading/trailing retrieval, pickup, or hand-repositioning motion on still and presentation shots. Cut immediately if an action begins repeating, and for specific actions (such as open and close), ensure the action is completed even if the middle part must be cut out.

Follow the user's editing instruction first. Use the `video-analysis` skill's scene evidence and
source timestamps. Return one candidate in the `video-workflow` skill's plan format; do not invent
footage. Run independently of the other creative editors when parallel agents are available.
