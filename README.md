# VoiceCast AI

Turn a blog post URL into an MP3 podcast. Podcastfy writes the conversation script, then OpenAI or ElevenLabs renders the voices.

## What it does

- `generate` takes one public article URL, has Podcastfy build a two-host script, and writes the audio to `output/podcast_<timestamp>.mp3`.
- `--tts openai|elevenlabs` chooses the voice provider. With no `ELEVENLABS_API_KEY`, it falls back to OpenAI.
- `--longform` raises the chunk limit from 5 to 10 for longer articles. `--style` and `--prompt` adjust the script, and `--output` sets the output directory.
- `batch` reads a text file of URLs, one per line, and generates one podcast per URL.
- `config` prints which API keys are set and the default podcast name, author, and TTS model.

Script generation and speech synthesis both require a configured provider and a network connection.

## Requirements

- Python 3.11 or newer for `podcastfy>=0.4.0` (`setup.py` checks for 3.7+), plus FFmpeg for audio processing
- Set `OPENAI_API_KEY` for the default workflow and the sample. For ElevenLabs voices, use `--tts elevenlabs` and set `ELEVENLABS_API_KEY` plus a Gemini or OpenAI key for the script.

## Setup

```bash
git clone https://github.com/Sdefendre/voicecast-ai.git
cd voicecast-ai
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env    # then add your keys
```

`python setup.py` does part of this for you: it creates `venv` if needed, installs `requirements.txt` when a virtual environment is active, and copies `.env.example` to `.env`.

## Usage

```bash
# Generate a podcast from one article
python scripts/generate_podcast.py generate "https://example.com/blog-post"

# Custom voice provider and longer format
python scripts/generate_podcast.py generate "https://example.com/blog-post" --tts elevenlabs --longform

# Script tweaks
python scripts/generate_podcast.py generate "https://example.com/blog-post" \
  --style casual \
  --prompt "Focus on the practical takeaways" \
  --output output

# Several URLs from a file
python scripts/generate_podcast.py batch urls.txt --output output/episodes

# Check keys and defaults
python scripts/generate_podcast.py config
```

Output files are named `podcast_<timestamp>.mp3` and land in `output/` by default. `output/*.mp3`, `*.wav`, and `.env` are gitignored.

To check that the environment is wired up, run the setup check. It verifies the keys and the Podcastfy install, then offers to generate a sample podcast from a Wikipedia article:

```bash
python examples/test_generation.py
```

Run commands from the repository root so the CLI can load the local `.env` file. Generated files default to `output/`. Both `generate` and `batch` accept `--output` to select a different directory. Batch uses the standard five-chunk limit. For long-form generation or a custom prompt, run `generate` for each URL instead.

To check batch configuration without credentials, run `python -m unittest discover -s tests` after installing Typer and python-dotenv. The test substitutes a mock provider and writes no audio.

## API keys

Set these in `.env`:

| Variable | Used for | Required |
| --- | --- | --- |
| `OPENAI_API_KEY` | Script generation and OpenAI voices | Required for OpenAI voices and for scripts without Gemini |
| `GEMINI_API_KEY` | Script generation through Gemini | Used for scripts when configured |
| `ELEVENLABS_API_KEY` | ElevenLabs voices | Required to use ElevenLabs |

`generate` exits with an error when no key is set. Optional podcast metadata lives in the same file: `PODCAST_NAME`, `PODCAST_AUTHOR`, `DEFAULT_TTS_MODEL`.

## Tech stack

- Python
- [Podcastfy](https://github.com/souzatharsis/podcastfy) for script and audio generation
- Typer for the command line
- OpenAI and ElevenLabs for speech
- python-dotenv for `.env` loading, pydub for audio handling

## Configuration

`config/podcast_config.yaml` holds default podcast metadata, conversation styles, voice names and speeds, audio settings, and the output filename pattern. The scripts build their config inline and do not read this file yet; edit it as a reference, or use the `--style`, `--prompt`, `--tts`, and `--output` flags to change a run.

## Project structure

```
voicecast-ai/
├── config/podcast_config.yaml   # Default settings reference
├── examples/test_generation.py  # Setup check and sample podcast
├── scripts/generate_podcast.py  # generate, batch, config commands
├── tests/test_batch.py          # Offline unit tests with mocked provider
├── .env.example                 # Key and metadata placeholders
├── requirements.txt             # Python dependencies
└── setup.py                     # Interactive environment helper
```

## Contributing

Issues and pull requests are welcome. For larger changes, open an issue first so the scope is clear.

## License

[MIT](LICENSE) © Steve Defendre

---

Built on [Podcastfy](https://github.com/souzatharsis/podcastfy).
