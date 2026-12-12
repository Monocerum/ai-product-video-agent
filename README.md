# AI Product Video Editing Agent

Edit product videos in Antigravity using local footage analysis, specialist editing skills, and
FFmpeg. The agent analyzes the footage, develops and reviews edit candidates, then renders a
vertical video. There is no separate Gemini API integration or API-key requirement.

## Prerequisites

- Antigravity with access to this workspace and its [agent skills](.agents/skills/).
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

3. The agent analyzes the footage locally and saves its scene JSON and screenshots under a unique
   `output/scene_screenshots/<run-id>/` folder. It captures the start of every scene marked
   `"keep"` in the JSON, then creates three independently developed plans, validates and reviews
   them, and renders the selected plan. When parallel agents are unavailable, it creates the
   candidates sequentially. The default output is 1080x1920, 30 fps MP4 with H.264 video and AAC
   audio.

The workflow requires access to the relevant skills and local media tools; it does not promise a
particular Antigravity model, built-in video viewer, or parallel-agent capability. Existing output
files must not be overwritten without permission.

## Skills

- [video-workflow](.agents/skills/video-workflow/SKILL.md): coordinate the end-to-end edit.
- [video-analysis](.agents/skills/video-analysis/SKILL.md): inspect local footage and record
  timestamped scene evidence.
- [scene-screenshotter](.agents/skills/scene-screenshotter/SKILL.md): capture source frames at
  relevant scene starts listed in the analysis JSON.
- [story-editor](.agents/skills/story-editor/SKILL.md): build a coherent product story.
- [feature-editor](.agents/skills/feature-editor/SKILL.md): prioritize distinct demonstrations.
- [short-form-editor](.agents/skills/short-form-editor/SKILL.md): focus on concise pacing.
- [edit-reviewer](.agents/skills/edit-reviewer/SKILL.md): validate and select a candidate.
- [video-render](.agents/skills/video-render/SKILL.md): render and verify the selected plan.

The previous Python/Gemini implementation and its tests are no longer part of the active workflow.
