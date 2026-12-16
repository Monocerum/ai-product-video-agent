---
name: video-subtitles
description: Create and integrate timed per-word captions (Taglish default, English, or Filipino) into edited product videos from final-video-analysis.json. Only use when the user explicitly requests captions in their instruction.
---

# Video Caption Creation and Integration

This skill belongs to the separate `video-subtitle-agent` and **must only be used when the user explicitly asks to add captions**. If the user does not request captions, do not generate or render any captions.

## 1. Verify authorization, language, and inputs

1. Confirm that the user explicitly requested captions. If not, stop immediately and do not modify the video.
2. Require the rendered video path, its duration and dimensions (`1080x1920` default), and `final-video-analysis.json`.
3. **Caption language choice:** Unless already specified by the user, ask via `ask_question` which caption language to use:
   - **Taglish (Recommended, default)** — natural Filipino + English mix (e.g., `"Pagbukas"` `"at"` `"pagsara"` `"ng"` `"lid"`).
   - **English** — concise English action captions (e.g., `"Opening"` `"and"` `"closing"` `"the"` `"lid"`).
   - **Filipino** — natural Filipino/Tagalog captions (e.g., `"Pagbukas"` `"at"` `"pagsara"` `"ng"` `"takip"`).

## 2. Create per-word `.srt` captions from `final-video-analysis.json`

1. For each scene (or paired start/end action) in `final-video-analysis.json` (`output_start_sec` to
   `output_end_sec`), write a concise, punchy **benefit-driven** caption phrase grounded in
   `observed_action`—highlighting what the action makes easier or better for the viewer rather than
   literally narrating the motion (for example, in Taglish: `"Madaling i-open at i-close ang straw"`,
   `"Puwede rin mag-sip o mag-pour"`, `"Madaling dalhin kahit saan"`, `"Madaling i-refill at linisin"`).
   Every stated benefit **must logically follow from what is visibly demonstrated**—never claim
   unproven traits like "leak-proof / iwas tapon" or "matibay" unless a spill or durability test is
   actually shown. Never invent unverified product claims or specs.
2. **Per-word `.srt` timing:** Split each scene's caption phrase into individual words. Distribute the words sequentially across `[output_start_sec, output_end_sec]` so **each `.srt` entry shows one word at a time** (non-overlapping, strictly ordered `HH:MM:SS,mmm --> HH:MM:SS,mmm`).
3. Save the per-word `.srt` file under `temp/` (for example `temp/<run-id>_captions.srt`).

## 3. Integrate captions into the video

1. Burn the `.srt` captions into a new output file under `output/` (never overwrite the uncaptioned render without permission), preserving upright `1080x1920`, `30 fps`, H.264, and AAC audio, using FFmpeg (`drawtext` with explicit font path on Windows when `libass`/`fontconfig` is unavailable, or `subtitles`).
2. **Opening & ending caption transitions:** Start opening captions after the video fade-in (`>= 0.25s`) and fade out / end closing captions before the video fades to black (`<= duration - 0.35s`) so captions never linger on a black screen.
3. Place captions in a clean, readable lower-middle safe zone so they do not obscure key product demonstrations, and report the `.srt` path, output video path, and language used back to the main agent.
