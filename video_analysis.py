"""Generate compact, timestamped video notes with the Gemini API."""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import math
import mimetypes
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Literal
import warnings

from google import genai
from google.genai import errors
from pydantic import BaseModel, ConfigDict, Field, ValidationError


MODEL = "gemini-4-hydrogen"
WINDOW_SECONDS = 30.0
VIDEO_FPS = 2.0
CONTENT_LAYERS = ("frames",)
MAX_OUTPUT_TOKENS = 2048
THINKING_LEVEL = "low"
POLL_TIMEOUT_SECONDS = 300
PROMPT = (
    "Analyze the video section as concise editing evidence. Describe visible actions, "
    "distinct product parts and views, framing, repetitions, accidental movements and "
    "failed takes. Mark uncertain footage uncertain, never invent detail. Return short "
    "segments in chronological order. start_sec and end_sec must be seconds relative "
    "to the beginning of the supplied section, not the original video. Use the full "
    "section and mark setup, dead air and repetition skippable. A segment boundary at "
    "the section edge does not imply the action is complete."
)


class Segment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start_sec: float = Field(ge=0)
    end_sec: float = Field(gt=0)
    action: str = Field(min_length=1, max_length=180)
    shot_type: Literal["wide", "close-up", "demo", "unboxing", "other"]
    usability: Literal["usable", "skippable", "repetitive", "uncertain"]


class SectionNotes(BaseModel):
    model_config = ConfigDict(extra="forbid")

    segments: list[Segment] = Field(min_length=1)


def validate_section(notes: SectionNotes, duration: float) -> None:
    previous_end = 0.0
    for segment in notes.segments:
        if (
            not math.isfinite(segment.start_sec)
            or not math.isfinite(segment.end_sec)
            or segment.start_sec < previous_end
            or segment.end_sec <= segment.start_sec
            or segment.end_sec > duration
            or not segment.action.strip()
        ):
            raise ValueError("Gemini returned invalid or out-of-order section timestamps.")
        previous_end = segment.end_sec


def probe(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    info = json.loads(result.stdout)
    video = next((stream for stream in info["streams"] if stream["codec_type"] == "video"), None)
    if video is None:
        raise ValueError(f"No video stream: {path}")
    duration = float(info["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError(f"Invalid source duration: {path}")
    return {
        "duration_sec": duration,
        "width": video["width"],
        "height": video["height"],
        "frame_rate": video["avg_frame_rate"],
        "has_audio": any(stream["codec_type"] == "audio" for stream in info["streams"]),
    }


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def cache_key(source_hash: str, start: float, end: float) -> str:
    data = {
        "source_sha256": source_hash,
        "model": MODEL,
        "start": start,
        "end": end,
        "fps": VIDEO_FPS,
        "content_layers": CONTENT_LAYERS,
        "prompt": PROMPT,
        "schema": SectionNotes.model_json_schema(),
        "max_output_tokens": MAX_OUTPUT_TOKENS,
        "thinking_level": THINKING_LEVEL,
    }
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def get_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    if not sys.stdin.isatty():
        raise ValueError(
            "A Gemini API key is required. Run the analyzer in an interactive terminal "
            "to enter it securely, or set GEMINI_API_KEY in the process environment."
        )
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            key = getpass.getpass("Gemini API key (input hidden): ").strip()
    except getpass.GetPassWarning as exc:
        raise ValueError(
            "A hidden prompt is unavailable. Set GEMINI_API_KEY in the process environment."
        ) from exc
    except (EOFError, KeyboardInterrupt) as exc:
        raise ValueError("Gemini API key entry cancelled.") from exc
    if not key:
        raise ValueError("Gemini API key cannot be empty.")
    return key


def upload_video(client: genai.Client, path: Path):
    mime_type, _ = mimetypes.guess_type(path.name)
    if not mime_type or not mime_type.startswith("video/"):
        raise ValueError(f"Cannot determine video MIME type: {path}")
    uploaded = client.files.upload(file=path, config={"mime_type": mime_type})
    deadline = time.monotonic() + POLL_TIMEOUT_SECONDS
    while uploaded.state is None or uploaded.state.name == "PROCESSING":
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Gemini video processing timed out: {path}")
        if not uploaded.name:
            raise ValueError("Gemini did not return an uploaded file name.")
        time.sleep(2)
        uploaded = client.files.get(name=uploaded.name)
    if uploaded.state.name != "ACTIVE" or not uploaded.uri or not uploaded.mime_type:
        raise ValueError(f"Gemini could not process video: {path}")
    return uploaded


def generate_section(client: genai.Client, uploaded, start: float, end: float) -> SectionNotes:
    response = client.interactions.create(
        model=MODEL,
        system_instruction=PROMPT,
        store=False,
        input=[
            {
                "type": "video",
                "uri": uploaded.uri,
                "mime_type": uploaded.mime_type,
                "processing": {
                    "type": "static",
                    "start_offset": f"{start}s",
                    "end_offset": f"{end}s",
                    "fps": VIDEO_FPS,
                    "content_layers": list(CONTENT_LAYERS),
                },
            },
            {
                "type": "text",
                "text": f"Describe this {end - start:.3f}-second section as JSON.",
            },
        ],
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": SectionNotes.model_json_schema(),
        },
        generation_config={"max_output_tokens": MAX_OUTPUT_TOKENS, "thinking_level": THINKING_LEVEL},
    )
    if response.status != "completed":
        raise ValueError(f"Gemini analysis did not complete (status: {response.status}).")
    if not response.output_text:
        raise ValueError("Gemini returned no structured analysis.")
    notes = SectionNotes.model_validate_json(response.output_text)
    validate_section(notes, end - start)
    if response.usage:
        print(
            f"Gemini input tokens: {response.usage.total_input_tokens}; "
            f"cached tokens: {response.usage.total_cached_tokens}",
            file=sys.stderr,
        )
    return notes


def analyze_sources(paths: list[Path], cache_dir: Path) -> dict:
    cache_dir.mkdir(parents=True, exist_ok=True)
    client = None
    videos = []
    for index, path in enumerate(paths, 1):
        info = probe(path)
        duration = info["duration_sec"]
        digest = file_hash(path)
        windows = []
        start = 0.0
        while start < duration:
            end = min(start + WINDOW_SECONDS, duration)
            windows.append((start, end, cache_dir / f"{cache_key(digest, start, end)}.json"))
            start = end

        uploaded = None
        segments = []
        for start, end, cache_path in windows:
            if cache_path.exists():
                notes = SectionNotes.model_validate_json(cache_path.read_text(encoding="utf-8"))
                validate_section(notes, end - start)
                print(f"Reused local notes for video {index}, {start:.2f}-{end:.2f}s.", file=sys.stderr)
            else:
                if client is None:
                    client = genai.Client(api_key=get_api_key())
                if uploaded is None:
                    uploaded = upload_video(client, path)
                notes = generate_section(client, uploaded, start, end)
                with cache_path.open("x", encoding="utf-8") as cache_file:
                    cache_file.write(notes.model_dump_json())
            for segment in notes.segments:
                item = segment.model_dump()
                item["start_sec"] = round(start + segment.start_sec, 6)
                item["end_sec"] = round(start + segment.end_sec, 6)
                segments.append(item)
        videos.append({"video_id": f"video_{index}", "source_path": str(path), **info, "segments": segments})
    return {
        "model": MODEL,
        "sampling_fps": VIDEO_FPS,
        "timestamp_precision": "approximate",
        "videos": videos,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", type=Path, help="Local videos, in source order")
    parser.add_argument("--output", required=True, type=Path, help="New JSON output path")
    parser.add_argument("--cache-dir", type=Path, default=Path("temp") / "gemini-analysis-cache")
    args = parser.parse_args()
    try:
        if args.output.exists():
            raise FileExistsError(f"Output already exists: {args.output}")
        result = analyze_sources(args.sources, args.cache_dir)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(result, output, indent=2, allow_nan=False)
            output.write("\n")
        print(f"Analysis saved to {args.output}")
        return 0
    except errors.APIError as exc:
        print(f"Gemini API request failed (HTTP {exc.code}, status: {exc.status}).", file=sys.stderr)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, ValidationError) as exc:
        print(f"Analysis failed: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
