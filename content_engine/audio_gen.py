"""
audio_gen.py — AI audio generation via Microsoft Edge TTS.

Converts any text to natural-sounding speech using Microsoft's Neural TTS
voices, saving the output as an MP3 file.

Supported voices:
  - en-US-AriaNeural    (US English, female, conversational)
  - en-US-GuyNeural     (US English, male, professional)
  - en-IN-NeerjaNeural  (Indian English, female, warm)
  - en-IN-PrabhatNeural (Indian English, male, clear)
"""

import asyncio
import logging
from pathlib import Path
from typing import Optional

import edge_tts

import config
from utils import ensure_dirs, timestamped_filename

# ── Logging ──────────────────────────────────────────────────────────────────
logger = logging.getLogger(__name__)

# ── Supported voices ─────────────────────────────────────────────────────────
SUPPORTED_VOICES: dict[str, str] = {
    "en-US-AriaNeural":    "Aria (US English · Female · Conversational)",
    "en-US-GuyNeural":     "Guy (US English · Male · Professional)",
    "en-IN-NeerjaNeural":  "Neerja (Indian English · Female · Warm)",
    "en-IN-PrabhatNeural": "Prabhat (Indian English · Male · Clear)",
}

# Default voice used when none is specified
DEFAULT_VOICE: str = "en-US-AriaNeural"


# ── Core async function ───────────────────────────────────────────────────────

async def generate_audio(
    text: str,
    output_path: str,
    voice: str = DEFAULT_VOICE,
) -> str:
    """
    Generate MP3 speech from *text* using Microsoft Edge TTS.

    Args:
        text:        The text to convert to speech. Must be non-empty.
        output_path: Absolute or relative path where the .mp3 file will be saved.
        voice:       Edge TTS voice name (must be in SUPPORTED_VOICES).

    Returns:
        The absolute path to the saved MP3 file.

    Raises:
        ValueError:  If *text* is empty or *voice* is not in SUPPORTED_VOICES.
        RuntimeError: If Edge TTS fails or the file cannot be saved.
    """
    # ── Validation ────────────────────────────────────────────────────────────
    if not text or not text.strip():
        raise ValueError("Text input must not be empty.")

    if voice not in SUPPORTED_VOICES:
        raise ValueError(
            f"Invalid voice '{voice}'. "
            f"Supported voices: {', '.join(SUPPORTED_VOICES.keys())}"
        )

    logger.info("Audio generation started.")
    logger.info("Voice selected: %s", voice)

    # ── Ensure output directory exists ────────────────────────────────────────
    output_file = Path(output_path)
    ensure_dirs(str(output_file.parent))

    # ── Run Edge TTS ─────────────────────────────────────────────────────────
    try:
        communicate = edge_tts.Communicate(text=text.strip(), voice=voice)
        await communicate.save(str(output_file))
    except Exception as exc:
        raise RuntimeError(
            f"Edge TTS failed to generate audio: {exc}"
        ) from exc

    # ── Verify the file was actually written ─────────────────────────────────
    if not output_file.exists() or output_file.stat().st_size == 0:
        raise RuntimeError(
            f"Audio file was not created or is empty: {output_file}"
        )

    abs_path = str(output_file.resolve())
    logger.info("Audio generated successfully.")
    logger.info("Output path: %s", abs_path)

    return abs_path


# ── Synchronous wrapper (Streamlit-safe) ─────────────────────────────────────

def generate_audio_sync(
    text: str,
    voice: str = DEFAULT_VOICE,
    output_path: Optional[str] = None,
) -> str:
    """
    Synchronous wrapper around :func:`generate_audio` for use in Streamlit
    and other synchronous callers that cannot ``await`` coroutines.

    Args:
        text:        The text to convert to speech. Must be non-empty.
        voice:       Edge TTS voice name (must be in SUPPORTED_VOICES).
        output_path: Optional explicit output path.  If omitted, a timestamped
                     filename is generated inside *config.AUDIO_DIR*.

    Returns:
        The absolute path to the saved MP3 file.

    Raises:
        ValueError:  If *text* is empty or *voice* is not in SUPPORTED_VOICES.
        RuntimeError: If Edge TTS fails or the file cannot be saved.
    """
    # Build a timestamped output path if none was supplied
    if output_path is None:
        ensure_dirs(config.AUDIO_DIR)
        filename = timestamped_filename("audio", "mp3")
        output_path = str(Path(config.AUDIO_DIR) / filename)

    # Run the async function in a new event loop.
    # asyncio.run() is safe here because Streamlit runs in a plain
    # synchronous context (no existing event loop in the calling thread).
    return asyncio.run(generate_audio(text, output_path, voice))
