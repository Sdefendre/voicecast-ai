# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

VoiceCast AI is a Python-based tool that converts blog posts and articles into AI-generated podcasts using the Podcastfy library. It supports multiple TTS (Text-to-Speech) providers including OpenAI and ElevenLabs, with configurable voice options and conversation styles.

## Development Commands

### Environment Setup
```bash
# Initial setup (creates venv and installs dependencies)
python setup.py

# Manual virtual environment setup
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Environment Configuration
```bash
# Copy environment template
cp .env.example .env
# Edit .env to add API keys (OPENAI_API_KEY, GEMINI_API_KEY, ELEVENLABS_API_KEY)
```

### Core Operations
```bash
# Generate podcast from URL
python scripts/generate_podcast.py generate "https://example.com/blog-post"

# Generate with specific TTS model
python scripts/generate_podcast.py generate "URL" --tts elevenlabs

# Generate long-form podcast
python scripts/generate_podcast.py generate "URL" --longform

# Batch generate from URL list
python scripts/generate_podcast.py batch urls.txt --output output/episodes

# Test installation and generate sample podcast
python examples/test_generation.py

# Run unit tests (mocked provider, no credentials required)
python -m unittest discover -s tests

# Check configuration and API key status
python scripts/generate_podcast.py config
```

## Architecture

### Core Components

**Main Script** (`scripts/generate_podcast.py`):
- CLI interface using Typer framework
- Handles URL processing, TTS model selection, and output configuration
- Integrates with Podcastfy library for content conversion
- Supports batch processing and custom prompts

**Setup Script** (`setup.py`):
- Environment verification and virtual environment creation
- Dependency installation with error handling
- API key validation and configuration assistance

**Test Script** (`examples/test_generation.py`):
- Setup verification and health checks
- Sample podcast generation using Wikipedia article
- Environment troubleshooting

### Configuration System

**YAML Configuration** (`config/podcast_config.yaml`):
- Reference template for podcast metadata, conversation settings, TTS voice options, and audio output settings
- Note: the scripts build configuration inline from CLI flags and do not read `config/podcast_config.yaml` yet

**Environment Variables** (`.env`):
- API keys for OpenAI, Gemini, and ElevenLabs
- Default podcast configuration overrides
- TTS model preferences

### Dependencies and Integration

**Core Dependencies**:
- `podcastfy>=0.4.0`: Main podcast generation engine
- `typer>=0.12.5`: CLI framework
- `python-dotenv>=1.0.1`: Environment variable management
- `pydub>=0.25.1`: Audio processing utilities

**AI Services Integration**:
- OpenAI: Script generation and voice synthesis
- Gemini: Alternative script generation
- ElevenLabs: Premium voice synthesis options

### Output Structure

Generated podcasts are saved to `output/` (or the directory passed to `--output`) with timestamp-based naming (`podcast_YYYYMMDD_HHMMSS.mp3`).

### Error Handling and Validation

The application includes comprehensive error handling for:
- Missing or invalid API keys
- Network connectivity issues during URL processing
- TTS service failures with automatic fallback options
- Output directory creation and file permissions

## Development Notes

### API Key Requirements
Configure both script generation and voice synthesis. The default CLI workflow and the sample require an OpenAI key.
- OpenAI API key enables both script generation and basic TTS
- ElevenLabs voices require a separate OpenAI or Gemini key for the script
- Gemini supplies the script when configured

### Conversation Styles
The CLI supports customizing generation through flags:
- `--style` for conversation style (e.g., casual, formal, humorous, educational)
- `--prompt` for custom generation instructions
- `--longform` to increase `max_num_chunks` from 5 to 10 (creativity defaults to 0.7)

### Audio Processing
- MP3 output written to `output/` (or `--output`)
- Optional playback prompt after generation using the OS default handler