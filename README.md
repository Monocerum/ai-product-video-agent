# AI Product Video Editing Agent

Edit product videos in Antigravity using a main editing agent, an independent reviewer, local
footage analysis, and FFmpeg. The main agent analyzes the footage, develops edit candidates, and
renders a vertical video; the reviewer checks the work at each stage. There is no separate Gemini
API integration or API-key requirement.

## Prerequisites

- Antigravity with access to this workspace, its [agent skills](.agents/skills/), and a separate
  reviewer agent.
- FFmpeg and FFprobe available on `PATH`.
- The agent must be able to inspect the video or extracted frames visually. If it cannot, it should
  report the limitation rather than invent scene descriptions.

## Usage

1. Open this repository in Antigravity and provide one or more local video paths, for example
   `input/product.mp4`. The existing `input/`, `temp/`, and `output/` directories are available for
   footage, intermediate files, and finished videos.
2. Ask the agent to use the `video-workflow` skill to edit the footage. Optionally supply editing
   instructions and an output path. For example:

   > Use video-workflow to create a concise vertical product showcase from
   > `input/product.mp4`, highlighting the distinct features.

3. The agent saves every source frame as a photo under `temp/<run-id>/frames/`, analyzes those
   photos in order, and records a description of each in its frame manifest. It saves scene JSON
   and screenshots under a unique
   `output/scene_screenshots/<run-id>/` folder. It captures the start of every scene marked
   `"keep"` in the JSON, then independently develops three plans sequentially, validates and
   reviews them, and renders the selected plan. A separate reviewer compares every photo with its
   description and checks the scene analysis, candidates, selected plan, and final output.
   Clips remain in original source order; multiple sources follow their supplied order. The
   default output is 1080x1920, 30 fps MP4 with H.264 video and AAC audio. Frame-by-frame photo
   extraction can require substantial storage.

The analysis tracks distinct product parts, significant views, action takes, and failure intervals.
The editor and reviewer use these to preserve complete actions and important views while excluding
accidental movements and other failed footage.

The workflow requires access to both skills and local media tools; it does not promise a particular
Antigravity model or built-in video viewer. If independent review or a required check is
unavailable, the agent reports the limitation rather than claiming the review passed. Existing
output files must not be overwritten without permission.

## Skills

[video-workflow](.agents/skills/video-workflow/SKILL.md) contains the complete workflow: footage
analysis, scene screenshots, story/feature/short-form planning, candidate selection, and rendering.
[video-review](.agents/skills/video-review/SKILL.md) independently checks those artifacts and the
rendered video against the original footage and user instructions.

The previous Python/Gemini implementation and its tests are no longer part of the active workflow.
