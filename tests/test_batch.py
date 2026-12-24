import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import generate_podcast as cli


def _fake_podcastfy_modules(generate_fn):
    pkg = types.ModuleType("podcastfy")
    pkg.__version__ = "0.4.3"
    client = types.ModuleType("podcastfy.client")
    client.generate_podcast = generate_fn
    pkg.client = client
    return {"podcastfy": pkg, "podcastfy.client": client}


class BatchTests(unittest.TestCase):
    def test_batch_defaults_and_output_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            urls = Path(tmp) / "urls.txt"
            urls.write_text("https://example.org/story\n")
            for output in (Path(tmp), Path(tmp) / "new" / "episodes"):
                with self.subTest(output=output):
                    request = Mock(side_effect=RuntimeError("test stop"))
                    with patch.object(cli, "setup_environment"), patch.dict(
                        "sys.modules", _fake_podcastfy_modules(request)
                    ), self.assertRaises(cli.typer.Exit):
                        cli.batch(str(urls), tts_model="openai", output_dir=str(output))

                    self.assertTrue(output.is_dir())
                    request.assert_called_once()
                    kwargs = request.call_args.kwargs
                    self.assertEqual(kwargs["urls"], ["https://example.org/story"])
                    self.assertEqual(kwargs["tts_model"], "openai")
                    self.assertIs(kwargs["longform"], False)
                    options = kwargs["conversation_config"]
                    self.assertEqual(options["max_num_chunks"], 5)
                    self.assertNotIn("conversation_style", options)
                    self.assertNotIn("user_instructions", options)
                    self.assertEqual(
                        Path(options["text_to_speech"]["output_directories"]["audio"]),
                        output,
                    )

    def test_generate_uses_podcastfy_client_api_and_moves_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "podcasts"

            def fake_generate_podcast(**kwargs):
                audio_dir = Path(kwargs["conversation_config"]["text_to_speech"]["output_directories"]["audio"])
                produced = audio_dir / "podcast_raw_hash.mp3"
                produced.write_bytes(b"ID3test")
                return str(produced)

            with patch.object(
                cli,
                "setup_environment",
                return_value={"OPENAI_API_KEY": "k", "GEMINI_API_KEY": None, "ELEVENLABS_API_KEY": None},
            ), patch.dict(
                "sys.modules", _fake_podcastfy_modules(fake_generate_podcast)
            ), patch.object(cli.typer, "confirm", return_value=False):
                cli.generate(
                    "https://example.org/story",
                    tts_model="openai",
                    longform=True,
                    output_dir=str(output),
                    conversation_style="casual",
                    custom_prompt="Focus on takeaways",
                )

            files = list(output.glob("podcast_*.mp3"))
            self.assertEqual(len(files), 1)
            self.assertEqual(files[0].read_bytes(), b"ID3test")
            self.assertFalse((output / "podcast_raw_hash.mp3").exists())
