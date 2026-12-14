# AI Product Video Editing Agent

The Gemini API produces concise, timestamped video notes. An editor uses those notes to plan and
render a product video, and an independent reviewer checks the plan and output. Clips remain in
the order of the original sources.

## Setup

- Python 3.10+ and FFmpeg/FFprobe on `PATH`.
- Antigravity with access to this workspace and a separate reviewer agent.
- A Gemini API key when uncached analysis is needed. Do not commit it or share it in chat.

```powershell
python -m pip install -r requirements.txt
```

Running analysis uploads the supplied video files to Google's Gemini API and may incur charges.
Use only footage you are authorized to upload. Gemini Files API uploads are retained by Google
until they expire; consult Google's current data-retention terms before use.

## Usage

Provide source videos and instructions to the `video-workflow` skill. It runs:

```powershell
python video_analysis.py "input\product.mp4" --output "output\scene_screenshots\run-id\scene-analysis.json"
```

Supply multiple source paths before `--output` in the desired source order. The output path must
be new. When an API request is needed, the analyzer uses `GEMINI_API_KEY` if set; otherwise it
prompts for the key with hidden input in an interactive terminal. Cached-only runs do not prompt.
For noninteractive runs, set the environment variable in the analyzer's process environment. Do
not paste the key into chat, a command, or a file.

Gemini 4 Hydrogen analyzes each video in 30-second windows sampled at 2 fps and returns
short structured action, shot-type, and usability notes. These values are configured in
[video_analysis.py](./video_analysis.py). Timestamps are approximate and brief events can be
missed; the editor or reviewer inspects specific source windows when needed.

The editor uses the notes to select clips and plan framing, captions, and audio cues. A separate
reviewer checks the notes, plan, and final video. The default render is 1080x1920, 30 fps MP4 with
H.264 video and AAC audio. Existing outputs are not overwritten.

## Caching

Matching section analyses are reused from `temp/gemini-analysis-cache/`; identical results do not
make another API request. Cache keys include the video content, section, model, sampling, prompt,
and response schema. Cached notes can contain footage descriptions, so protect the cache like the
source files. Delete specific cache files when a fresh analysis is needed.

Gemini 4 Hydrogen supports **implicit** context caching, not explicit cache objects. Requests keep
the system prompt and other shared settings stable; Google may reuse eligible matching prefixes,
but cache hits and savings are not guaranteed. The analyzer reports API usage and cached token
counts when provided. Different video windows are different inputs and need not share cached
media context. See [Google's caching documentation](https://aistudio.google.com/docs/caching).

## Skills

- [video-workflow](.agents/skills/video-workflow/SKILL.md): analyze, edit, and render.
- [video-review](.agents/skills/video-review/SKILL.md): independently review notes and output.
