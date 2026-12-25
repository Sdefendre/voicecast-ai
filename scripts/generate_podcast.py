#!/usr/bin/env python3
"""
Main podcast generation script for VoiceCast AI
Converts blog posts to podcasts using Podcastfy
"""

import os
import shutil
import sys
import typer
from pathlib import Path
from typing import Optional
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = typer.Typer()

def _open_audio_file(output_file: Path) -> None:
    """Open an audio file in the system default player without a shell."""
    import subprocess

    path = str(output_file)
    try:
        if sys.platform == "win32":
            os.startfile(path)
        else:
            launcher = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.run([launcher, path], check=True)
    except (OSError, subprocess.CalledProcessError):
        typer.echo(f"Playback unavailable. Open the saved file manually: {path}", err=True)


def setup_environment():
    """Verify environment setup and API keys"""
    api_keys = {
        'OPENAI_API_KEY': os.getenv('OPENAI_API_KEY'),
        'GEMINI_API_KEY': os.getenv('GEMINI_API_KEY'),
        'ELEVENLABS_API_KEY': os.getenv('ELEVENLABS_API_KEY')
    }
    
    # Check if at least one API key is present
    if not any(api_keys.values()):
        typer.echo("❌ No API keys found! Please set up your .env file.")
        typer.echo("   Copy .env.example to .env and add your API keys.")
        raise typer.Exit(1)
    
    # Show which services are available
    typer.echo("✅ Available services:")
    for key, value in api_keys.items():
        if value:
            service = key.replace('_API_KEY', '')
            typer.echo(f"   - {service}")
    
    return api_keys

def script_options(api_keys):
    """Use Podcastfy's default Gemini script model when that key is available."""
    if api_keys.get("GEMINI_API_KEY"):
        return {}
    if api_keys.get("OPENAI_API_KEY"):
        return {"llm_model_name": "gpt-4o-mini", "api_key_label": "OPENAI_API_KEY"}
    raise ValueError("Script generation requires an OpenAI or Gemini API key.")


def batch_urls(urls_file: str):
    """Yield non-empty URL entries without retaining the whole batch in memory."""
    with open(urls_file, "r") as source:
        for line in source:
            url = line.strip()
            if url:
                yield url


@app.command()
def generate(
    url: str = typer.Argument(..., help="URL of the blog post to convert"),
    tts_model: str = typer.Option("openai", "--tts", help="TTS model: openai or elevenlabs"),
    longform: bool = typer.Option(False, "--longform", help="Generate longer podcast format"),
    output_dir: str = typer.Option("output", "--output", help="Output directory for podcast"),
    conversation_style: Optional[str] = typer.Option(None, "--style", help="Conversation style"),
    custom_prompt: Optional[str] = typer.Option(None, "--prompt", help="Custom prompt for generation")
):
    """
    Generate a podcast from a blog post URL
    """
    typer.echo(f"🎙️ VoiceCast AI - Podcast Generator")
    typer.echo(f"=" * 40)
    
    # Setup environment
    api_keys = setup_environment()
    
    # Validate TTS model
    if tts_model == "elevenlabs" and not api_keys['ELEVENLABS_API_KEY']:
        typer.echo("⚠️  ElevenLabs API key not found, falling back to OpenAI")
        tts_model = "openai"
    if tts_model == "openai" and not api_keys.get("OPENAI_API_KEY"):
        typer.echo("OpenAI voices require OPENAI_API_KEY.")
        raise typer.Exit(1)
    
    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    typer.echo(f"\n📄 Source: {url}")
    typer.echo(f"🎤 Voice Model: {tts_model}")
    typer.echo(f"📝 Format: {'Long-form' if longform else 'Standard'}")
    
    # Generate timestamp for unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_path / f"podcast_{timestamp}.mp3"
    
    try:
        # Import podcastfy here to avoid import errors if not installed
        from podcastfy.client import generate_podcast

        typer.echo(f"\n⏳ Generating podcast... (this may take a few minutes)")

        # Build Podcastfy conversation configuration
        conversation_config = {
            "creativity": 0.7,
            "max_num_chunks": 10 if longform else 5,
            "text_to_speech": {
                "output_directories": {
                    "audio": str(output_path),
                },
            },
        }

        if conversation_style:
            conversation_config["conversation_style"] = [conversation_style]

        if custom_prompt:
            conversation_config["user_instructions"] = custom_prompt

        # Generate the podcast
        result = generate_podcast(
            urls=[url],
            tts_model=tts_model,
            conversation_config=conversation_config,
            longform=longform,
            **script_options(api_keys),
        )

        if not result or not Path(result).exists():
            raise RuntimeError("Podcastfy did not produce an audio file.")

        generated_path = Path(result)
        if generated_path.resolve() != output_file.resolve():
            shutil.move(str(generated_path), str(output_file))

        typer.echo(f"\n✅ Podcast generated successfully!")
        typer.echo(f"📍 Location: {output_file}")
        typer.echo(f"📊 Size: {output_file.stat().st_size / (1024*1024):.2f} MB")
        
        # Play prompt (optional)
        if typer.confirm("\n🎧 Would you like to play the podcast now?"):
            _open_audio_file(output_file)
        
    except ModuleNotFoundError as e:
        if e.name and e.name.split(".")[0] == "podcastfy":
            typer.echo("\n❌ Podcastfy not installed! Please run:")
            typer.echo("   pip install -r requirements.txt")
            raise typer.Exit(1)
        typer.echo(f"\n❌ Missing dependency: {e}")
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"\n❌ Error generating podcast: {e}")
        raise typer.Exit(1)

@app.command()
def batch(
    urls_file: str = typer.Argument(..., help="Text file containing URLs (one per line)"),
    tts_model: str = typer.Option("openai", "--tts", help="TTS model: openai or elevenlabs"),
    output_dir: str = typer.Option("output", "--output", help="Output directory for podcasts")
):
    """
    Generate podcasts from multiple URLs listed in a file
    """
    typer.echo(f"🎙️ Batch Podcast Generation")
    
    # Read URLs from file
    try:
        total = sum(1 for _ in batch_urls(urls_file))
    except FileNotFoundError:
        typer.echo(f"❌ File not found: {urls_file}")
        raise typer.Exit(1)
    
    typer.echo(f"📋 Found {total} URLs to process")
    
    # Process each URL
    for i, url in enumerate(batch_urls(urls_file), 1):
        typer.echo(f"\n[{i}/{total}] Processing: {url}")
        # A direct Python call bypasses Typer's CLI option resolution.
        generate(
            url, tts_model=tts_model, output_dir=output_dir, longform=False,
            conversation_style=None, custom_prompt=None,
        )

@app.command()
def config():
    """
    Show current configuration and API key status
    """
    typer.echo("🔧 VoiceCast AI Configuration")
    typer.echo("=" * 40)
    
    # Check API keys
    api_keys = {
        'OPENAI_API_KEY': os.getenv('OPENAI_API_KEY'),
        'GEMINI_API_KEY': os.getenv('GEMINI_API_KEY'),
        'ELEVENLABS_API_KEY': os.getenv('ELEVENLABS_API_KEY')
    }
    
    typer.echo("\nAPI Keys Status:")
    for key, value in api_keys.items():
        status = "✅ Configured" if value else "❌ Not set"
        service = key.replace('_API_KEY', '')
        typer.echo(f"  {service}: {status}")
    
    # Show other config
    typer.echo(f"\nDefault Settings:")
    typer.echo(f"  Podcast Name: {os.getenv('PODCAST_NAME', 'VoiceCast AI Podcast')}")
    typer.echo(f"  Author: {os.getenv('PODCAST_AUTHOR', 'Not set')}")
    typer.echo(f"  Default TTS: {os.getenv('DEFAULT_TTS_MODEL', 'openai')}")

if __name__ == "__main__":
    app()
