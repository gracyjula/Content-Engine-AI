# 🚀 AI Content Engine

Generate a complete AI-powered marketing campaign — tagline, blog intro, social posts, hero image, promotional video, and audio narration — from a single brief.

---

## Pipeline Architecture

```
User Input (Product · Audience · Tone · Voice)
        │
        ▼
  Campaign Tagline          [OpenRouter · GPT-4.1-mini · Few-shot]
        │
        ▼
  Blog Introduction         [OpenRouter · GPT-4.1-mini · Role Prompting]
        │
        ▼
  Social Media Posts        [OpenRouter · GPT-4.1-mini · Structured JSON Output]
        │
        ▼
  Image Prompt              [Programmatic construction from tone style map]
        │
        ▼
  Hero Image                [FLUX.1-dev · Pollinations.AI (free)]
        │
        ▼
  Video Prompt              [Programmatic construction]
        │
        ▼
  Promotional Video (mp4)   [Local Ken Burns zoom effect · imageio + Pillow]
        │
        ▼
  Audio Narration (mp3)     [Microsoft Edge TTS · edge-tts]
```

---

## Project Structure

```
content_engine/
├── app.py                  # Streamlit UI and pipeline orchestration
├── config.py               # Environment variable loading
├── text_gen.py             # LLM text generation (tagline, blog, social)
├── image_gen.py            # FLUX.1-dev image generation
├── video_gen.py            # Promotional video generation (Ken Burns)
├── audio_gen.py            # Edge TTS audio narration generation  ← NEW
├── utils.py                # Retry decorator, JSON parser, file helpers
├── requirements.txt
├── .env.example
├── .gitignore
└── assets/
    ├── generated_images/   # Saved hero images (.jpg)
    ├── generated_videos/   # Saved promotional videos (.mp4)
    └── generated_audio/    # Saved audio narrations (.mp3)  ← NEW
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-org/ai-content-engine.git
cd ai-content-engine/content_engine
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

All dependencies, including `edge-tts` for audio generation, are installed in one step.

---

## Configure API Keys

Copy the example env file and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env`:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openai/gpt-4.1-mini
```

> **Note:** Image generation uses Pollinations.AI (free, no key required).
> Video generation is local (no API key required).
> Audio generation uses Microsoft Edge TTS via the `edge-tts` package (free, no API key required).

| Variable | Where to get it |
|---|---|
| `OPENROUTER_API_KEY` | https://openrouter.ai/keys |

---

## Run the Application

```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**.

---

## Usage

1. Enter **Product Name**, **Target Audience**, and select a **Brand Tone** in the sidebar.
2. Select a **Narration Voice** from the Audio Settings section in the sidebar.
3. Click **✨ Generate Campaign**.
4. Watch the pipeline execute sequentially with live progress updates:
   - Tagline, blog intro, and social posts are generated.
   - Hero image is generated via FLUX.1-dev.
   - Promotional video is created locally.
   - Audio narration is synthesized using Edge TTS.
5. Preview audio directly in the browser using the built-in audio player.
6. Download the video and audio files using their respective **⬇️ Download** buttons.

---

## Audio Generation

### Overview

Audio narration is powered by **Microsoft Edge TTS** via the open-source `edge-tts` Python package. No API key or account is required.

The narration script is automatically composed from the generated tagline and blog introduction, then converted to natural-sounding speech.

### Supported Voices

| Voice ID | Description |
|---|---|
| `en-US-AriaNeural` | Aria — US English · Female · Conversational (default) |
| `en-US-GuyNeural` | Guy — US English · Male · Professional |
| `en-IN-NeerjaNeural` | Neerja — Indian English · Female · Warm |
| `en-IN-PrabhatNeural` | Prabhat — Indian English · Male · Clear |

### How It Works

1. The pipeline composes a narration script: `tagline + blog intro + call to action`.
2. `generate_audio_sync()` is called with the script and the selected voice ID.
3. Internally, `edge_tts.Communicate` streams TTS audio from Microsoft's servers.
4. The MP3 file is saved to `assets/generated_audio/` with a timestamped filename.
5. Streamlit's `st.audio()` renders the player directly in the browser.
6. A download button lets users save the MP3 locally.

### Programmatic Usage

You can use the audio module independently:

```python
from audio_gen import generate_audio_sync, generate_audio

# Synchronous (use in regular scripts or Streamlit)
audio_path = generate_audio_sync(
    text="Your marketing script here.",
    voice="en-US-AriaNeural",
)
print(f"Saved to: {audio_path}")

# Async (use in async contexts)
import asyncio

async def main():
    path = await generate_audio(
        text="Your marketing script here.",
        output_path="assets/generated_audio/my_audio.mp3",
        voice="en-GB-SoniaNeural",
    )
    print(f"Saved to: {path}")

asyncio.run(main())
```

### Error Handling

The audio module handles the following error cases:

| Error | Cause | Handling |
|---|---|---|
| `ValueError` | Empty text input | Raised immediately before network call |
| `ValueError` | Invalid voice ID | Raised with list of valid voices |
| `RuntimeError` | Edge TTS network failure | Raised with original exception detail |
| `RuntimeError` | Output file not written | Raised if file is missing or zero bytes |

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit 1.35 |
| LLM | OpenRouter · GPT-4.1-mini |
| Image | FLUX.1-dev · Pollinations.AI (free) |
| Video | Local · imageio + Pillow + NumPy |
| Audio | Microsoft Edge TTS · edge-tts 7.0.2 |
| Language | Python 3.11+ |

---

## Dependencies

```
streamlit==1.35.0
requests==2.32.3
python-dotenv==1.0.1
Pillow==10.3.0
imageio[pyav]==2.37.3
numpy==1.26.4
edge-tts==7.0.2
```

---

## Prompt Engineering Techniques

| Output | Technique |
|---|---|
| Tagline | Few-shot prompting (tone-specific examples) |
| Blog Intro | Role prompting with injected context |
| Social Posts | Structured output (JSON schema enforcement) |
| Image Prompt | Programmatic construction with style map |
| Video Prompt | Cinematic motion descriptor template |
| Audio Script | Composed from tagline + blog intro + CTA |
