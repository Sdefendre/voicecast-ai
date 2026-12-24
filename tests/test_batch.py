import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import generate_podcast as cli


class BatchTests(unittest.TestCase):
    def test_batch_defaults_and_output_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            urls = Path(tmp) / "urls.txt"
            urls.write_text("https://example.org/story\n")
            for output in (Path(tmp), Path(tmp) / "new" / "episodes"):
                with self.subTest(output=output):
                    provider = Mock()
                    request = provider.Podcastfy.return_value.generate_podcast
                    # Stop at the provider boundary without a network call or media.
                    request.side_effect = RuntimeError("test stop")
                    with patch.object(cli, "setup_environment"), patch.dict(
                        "sys.modules", {"podcastfy": provider}
                    ), self.assertRaises(cli.typer.Exit):
                        cli.batch(str(urls), tts_model="openai", output_dir=str(output))

                    self.assertTrue(output.is_dir())
                    request.assert_called_once()
                    config = request.call_args.kwargs["config"]
                    options = config["conversation_config"]
                    self.assertEqual(options["max_num_chunks"], 5)
                    self.assertNotIn("conversation_style", options)
                    self.assertNotIn("custom_prompt", options)
                    self.assertEqual(Path(config["output_path"]).parent, output)
