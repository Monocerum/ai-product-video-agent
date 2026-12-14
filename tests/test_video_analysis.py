import json
import getpass
import shutil
import subprocess
import tempfile
import unittest
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import video_analysis


class AnalysisTests(unittest.TestCase):
    def test_environment_key_avoids_prompt(self):
        with (
            patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}, clear=True),
            patch.object(video_analysis.getpass, "getpass") as prompt,
        ):
            self.assertEqual(video_analysis.get_api_key(), "test-key")
        prompt.assert_not_called()

    def test_missing_key_prompts_with_hidden_input(self):
        with (
            patch.dict("os.environ", {}, clear=True),
            patch.object(video_analysis.sys.stdin, "isatty", return_value=True),
            patch.object(video_analysis.getpass, "getpass", return_value="test-key") as prompt,
        ):
            self.assertEqual(video_analysis.get_api_key(), "test-key")
        prompt.assert_called_once_with("Gemini API key (input hidden): ")

    def test_missing_key_without_terminal_fails_without_prompting(self):
        with (
            patch.dict("os.environ", {}, clear=True),
            patch.object(video_analysis.sys.stdin, "isatty", return_value=False),
            patch.object(video_analysis.getpass, "getpass") as prompt,
        ):
            with self.assertRaisesRegex(ValueError, "interactive terminal"):
                video_analysis.get_api_key()
        prompt.assert_not_called()

    def test_hidden_prompt_failures_are_reported(self):
        def warn_unmasked(*args, **kwargs):
            warnings.warn("Cannot disable echo", getpass.GetPassWarning)

        with (
            patch.dict("os.environ", {}, clear=True),
            patch.object(video_analysis.sys.stdin, "isatty", return_value=True),
        ):
            for result, message in [
                (warn_unmasked, "hidden prompt is unavailable"),
                (lambda *args, **kwargs: "  ", "cannot be empty"),
                (EOFError(), "entry cancelled"),
            ]:
                with self.subTest(message=message):
                    with patch.object(video_analysis.getpass, "getpass", side_effect=result):
                        with self.assertRaisesRegex(ValueError, message):
                            video_analysis.get_api_key()

    def test_windows_are_cached_and_offsets_are_source_relative(self):
        requests = []
        uploaded = SimpleNamespace(uri="file-uri", mime_type="video/mp4")

        def create(**kwargs):
            requests.append(kwargs)
            processing = kwargs["input"][0]["processing"]
            duration = float(processing["end_offset"][:-1]) - float(processing["start_offset"][:-1])
            notes = {
                "segments": [
                    {
                        "start_sec": 0.0,
                        "end_sec": duration,
                        "action": "Product display",
                        "shot_type": "demo",
                        "usability": "usable",
                    }
                ]
            }
            return SimpleNamespace(status="completed", output_text=json.dumps(notes), usage=None)

        client = SimpleNamespace(interactions=SimpleNamespace(create=create))
        info = {
            "duration_sec": 35.0,
            "width": 1080,
            "height": 1920,
            "frame_rate": "30/1",
            "has_audio": False,
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.mp4"
            source.write_bytes(b"synthetic-video")
            with (
                patch.object(video_analysis, "probe", return_value=info),
                patch.object(video_analysis.genai, "Client", return_value=client) as factory,
                patch.object(video_analysis, "upload_video", return_value=uploaded) as upload,
                patch.dict("os.environ", {}, clear=True),
                patch.object(video_analysis.sys.stdin, "isatty", return_value=True),
                patch.object(video_analysis.getpass, "getpass", return_value="test-key") as prompt,
            ):
                first = video_analysis.analyze_sources([source], root / "cache")
                with (
                    patch.dict("os.environ", {}, clear=True),
                    patch.object(video_analysis, "get_api_key", side_effect=AssertionError("unexpected prompt")),
                ):
                    second = video_analysis.analyze_sources([source], root / "cache")

            self.assertEqual(first, second)
            self.assertEqual([(s["start_sec"], s["end_sec"]) for s in first["videos"][0]["segments"]],
                             [(0.0, 30.0), (30.0, 35.0)])
            self.assertEqual(len(requests), 2)
            self.assertEqual(requests[0]["input"][0]["processing"]["fps"], video_analysis.VIDEO_FPS)
            self.assertEqual(requests[1]["input"][0]["processing"]["start_offset"], "30.0s")
            self.assertEqual(requests[0]["generation_config"]["max_output_tokens"], 2048)
            self.assertEqual(requests[0]["system_instruction"], requests[1]["system_instruction"])
            upload.assert_called_once()
            factory.assert_called_once_with(api_key="test-key")
            prompt.assert_called_once()

    def test_rejects_bad_segment_bounds_and_order(self):
        def notes(segments):
            return video_analysis.SectionNotes.model_validate({
                "segments": [
                    {
                        "start_sec": start,
                        "end_sec": end,
                        "action": "Lid",
                        "shot_type": "close-up",
                        "usability": "uncertain",
                    }
                    for start, end in segments
                ]
            })

        for intervals in [[(1, 1)], [(0, 11)], [(2, 4), (3, 5)]]:
            with self.subTest(intervals=intervals):
                with self.assertRaises(ValueError):
                    video_analysis.validate_section(notes(intervals), 10)

    def test_cache_key_changes_with_settings_and_source(self):
        original = video_analysis.cache_key("source-a", 0.0, 30.0)
        self.assertNotEqual(original, video_analysis.cache_key("source-b", 0.0, 30.0))
        self.assertNotEqual(original, video_analysis.cache_key("source-a", 30.0, 60.0))
        with patch.object(video_analysis, "VIDEO_FPS", 4.0):
            self.assertNotEqual(original, video_analysis.cache_key("source-a", 0.0, 30.0))

    def test_empty_api_response_fails(self):
        client = SimpleNamespace(interactions=SimpleNamespace(
            create=lambda **kwargs: SimpleNamespace(status="completed", output_text="", usage=None)
        ))
        with self.assertRaisesRegex(ValueError, "no structured analysis"):
            video_analysis.generate_section(client, SimpleNamespace(uri="uri", mime_type="video/mp4"), 0, 1)

    def test_incomplete_response_is_not_accepted(self):
        client = SimpleNamespace(interactions=SimpleNamespace(
            create=lambda **kwargs: SimpleNamespace(status="incomplete", output_text="{}", usage=None)
        ))
        with self.assertRaisesRegex(ValueError, "did not complete"):
            video_analysis.generate_section(client, SimpleNamespace(uri="uri", mime_type="video/mp4"), 0, 1)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg tools unavailable")
    def test_synthetic_video_with_mocked_gemini(self):
        response = {
            "segments": [{
                "start_sec": 0.0,
                "end_sec": 1.0,
                "action": "Test pattern",
                "shot_type": "other",
                "usability": "usable",
            }]
        }
        client = SimpleNamespace(interactions=SimpleNamespace(
            create=lambda **kwargs: SimpleNamespace(
                status="completed", output_text=json.dumps(response), usage=None
            )
        ))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "synthetic.mp4"
            subprocess.run(
                ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=64x64:rate=5:duration=1",
                 "-c:v", "mpeg4", str(source)],
                check=True,
            )
            with (
                patch.object(video_analysis.genai, "Client", return_value=client),
                patch.object(video_analysis, "upload_video", return_value=SimpleNamespace(
                    uri="test-uri", mime_type="video/mp4"
                )),
                patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}),
            ):
                result = video_analysis.analyze_sources([source], root / "cache")
            self.assertEqual(result["videos"][0]["duration_sec"], 1.0)
            self.assertEqual(result["videos"][0]["segments"][0]["action"], "Test pattern")


if __name__ == "__main__":
    unittest.main()
