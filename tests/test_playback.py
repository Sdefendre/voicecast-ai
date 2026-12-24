import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import generate_podcast as cli


class PlaybackTests(unittest.TestCase):
    def test_playback_avoids_shell_interpolation_for_metacharacters_and_spaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "injected"
            output_dir = Path(tmp) / f"my podcasts; touch {marker} #"

            with patch("subprocess.run") as run_mock, patch.object(cli.sys, "platform", "darwin"):
                cli._open_audio_file(output_dir / "episode.mp3")

            self.assertFalse(marker.exists())
            run_mock.assert_called_once()
            argv = run_mock.call_args.args[0]
            self.assertEqual(argv[0], "open")
            self.assertEqual(Path(argv[1]).parent, output_dir)
            self.assertFalse(run_mock.call_args.kwargs.get("shell", False))
