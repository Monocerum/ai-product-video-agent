---
name: edit-reviewer
description: Compare validated edit candidates and select the best fit for the user's request.
---

# Edit Reviewer

Review the candidate plans against the user's instruction and analyzed footage:

1. Prioritize instruction fit and clear visual evidence from the source scenes.
2. Compare coverage of distinct strong moments, narrative flow, and pacing.
3. Prefer concise plans that avoid duplicates anywhere in the video (penalize both consecutive and non-consecutive repeated demonstrations of the same feature/action, as well as repeated actions inside a single clip), setup, dead air, weak framing, fails/bloopers (such as accidental drops, near-falls, or failed demonstrations), and retained leading/trailing retrieval or hand-repositioning motion on still/presentation scenes. Clips should generally be around 2-5 seconds each (10 seconds maximum only when absolutely necessary), with ~3 seconds sufficient for general product-display scenes; ensure specific actions (such as open and close) are completed even if the middle had to be cut, and penalize overly long clips with uncut middle holds.
4. Select exactly one supplied candidate ID. Do not invent IDs or propose new timestamps.
5. Give a brief rationale that cites the criteria behind the choice.

Before comparing candidates, verify every clip references an analyzed source, has finite numeric
timestamps satisfying `0 <= start_seconds < end_seconds <= source duration`, has a nonempty
reason, and does not overlap another clip from that source. Reject invalid candidates and explain
the errors. If none are valid, request corrected candidates instead of selecting one.

Return the selected candidate ID and a brief rationale without changing or merging plans. Pass
the selected validated plan to `video-render`.
