"""Upload an edited video as a draft to TikTok using the TikTok Content Posting API."""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request


INIT_URL = "https://open.tiktokapis.com/v2/post/publish/inbox/video/init/"
STATUS_URL = "https://open.tiktokapis.com/v2/post/publish/status/fetch/"
DEFAULT_CHUNK_SIZE = 10 * 1024 * 1024  # 10 MB
POLL_TIMEOUT_SECONDS = 300


def _read_env_file_key(name: str) -> str:
    for env_path in (Path.cwd() / ".env", Path(__file__).resolve().parent / ".env"):
        if not env_path.is_file():
            continue
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            if k.strip() == name:
                val = v.strip()
                if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                    val = val[1:-1]
                if val:
                    return val
    return ""


def get_access_token() -> str:
    token = os.environ.get("TIKTOK_ACCESS_TOKEN", "").strip()
    if token:
        return token
    token = _read_env_file_key("TIKTOK_ACCESS_TOKEN")
    if token:
        return token
    raise ValueError(
        "TIKTOK_ACCESS_TOKEN is required. Set it in the process environment or .env "
        "(requires TikTok Content Posting API video.upload scope)."
    )


def _post_json(url: str, token: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def upload_draft(video_path: Path, chunk_size: int = DEFAULT_CHUNK_SIZE) -> dict:
    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")
    token = get_access_token()
    video_size = video_path.stat().st_size
    if video_size <= 0:
        raise ValueError(f"Video file is empty: {video_path}")

    effective_chunk = min(chunk_size, video_size)
    total_chunks = math.ceil(video_size / effective_chunk)

    init_resp = _post_json(
        INIT_URL,
        token,
        {
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": video_size,
                "chunk_size": effective_chunk,
                "total_chunk_count": total_chunks,
            }
        },
    )
    err = init_resp.get("error", {})
    if err.get("code") not in (None, "ok"):
        raise RuntimeError(f"TikTok init failed: {err}")

    data = init_resp.get("data", {})
    publish_id = data.get("publish_id")
    upload_url = data.get("upload_url")
    if not publish_id or not upload_url:
        raise RuntimeError(f"TikTok init did not return publish_id/upload_url: {init_resp}")

    with video_path.open("rb") as f:
        offset = 0
        while offset < video_size:
            chunk = f.read(effective_chunk)
            if not chunk:
                break
            end = offset + len(chunk) - 1
            req = urllib.request.Request(
                upload_url,
                data=chunk,
                method="PUT",
                headers={
                    "Content-Type": "video/mp4",
                    "Content-Length": str(len(chunk)),
                    "Content-Range": f"bytes {offset}-{end}/{video_size}",
                },
            )
            with urllib.request.urlopen(req, timeout=180) as resp:
                if resp.status not in (200, 201, 206):
                    raise RuntimeError(f"Chunk upload failed with HTTP {resp.status}")
            offset = end + 1

    deadline = time.monotonic() + POLL_TIMEOUT_SECONDS
    while True:
        status_resp = _post_json(STATUS_URL, token, {"publish_id": publish_id})
        status_data = status_resp.get("data", {})
        status = status_data.get("status")
        if status in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"):
            return {"publish_id": publish_id, "status": status, "data": status_data}
        if status == "FAILED":
            raise RuntimeError(f"TikTok draft processing failed: {status_data}")
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Timed out waiting for TikTok draft status (publish_id={publish_id}).")
        time.sleep(3)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="Path to the rendered MP4 video")
    parser.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE, help="Upload chunk size in bytes")
    args = parser.parse_args()
    try:
        result = upload_draft(args.video, chunk_size=args.chunk_size)
        print(json.dumps(result, indent=2))
        return 0
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"TikTok API HTTP {exc.code}: {body}", file=sys.stderr)
    except Exception as exc:
        print(f"TikTok draft upload failed: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
