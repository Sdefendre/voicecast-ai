import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import generate_podcast as cli


class PlaybackTests(unittest.TestCase):
    def test_playback_avoids_shell_interpolation_for_metacharacters_and_spaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "injected"
            output_dir = Path(tmp) / f"my podcasts; touch {marker} #"

            def fake_generate(urls, config):
                Path(config["output_path"]).write_bytes(b"mp3")
                return config["output_path"]

            provider = Mock()
            provider.Podcastfy.return_value.generate_podcast.side_effect = fake_generate

            with patch.object(
                cli, "setup_environment", return_value={"OPENAI_API_KEY": "k", "GEMINI_API_KEY": None, "ELEVENLABS_API_KEY": None}
            ), patch.dict("sys.modules", {"podcastfy": provider}), patch.object(
                cli.typer, "confirm", return_value=True
            ), patch.object(cli.subprocess, "run") as run_mock, patch.object(
                cli.sys, "platform", "darwin"
            ):
                cli.generate(
                    "https://example.org/story",
                    tts_model="openai",
                    longform=False,
                    output_dir=str(output_dir),
                    conversation_style=None,
                    custom_prompt=None,
                )

            self.assertFalse(marker.exists())
            run_mock.assert_called_once()
            argv = run_mock.call_args.args[0]
            self.assertEqual(argv[0], "open")
            self.assertEqual(Path(argv[1]).parent, output_dir)
            self.assertFalse(run_mock.call_args.kwargs.get("shell", False))
