# Gadget Glow Video Engine

Manual first-stage renderer for vertical Gadget Glow product ads.

## Run
1. Open Actions → Render Gadget Glow Reel → Run workflow.
2. Enter product title, product code, public product image URL, and optional verified offer text.
3. Optional: provide a publicly accessible MP3/WAV Hinglish voice-over URL.
4. Download the `gadget-glow-reel` artifact after the workflow completes.

## Output
- MP4, 1080×1920 (9:16), 12 seconds.
- Branded Gadget Glow end card and product search code.
- Product image layout with a gentle motion treatment.
- Optional supplied voice-over audio.

## Current scope / limitations
This is a rendering prototype, not the full automated ad pipeline. It does not yet generate Hinglish TTS, compose multiple independent product footage scenes, add music, fetch offers, upload the MP4 to a public video host, or publish Instagram Reels. Do not disable the existing image-post flow until those integrations are built and tested. Running this workflow does not publish anything to Instagram.
