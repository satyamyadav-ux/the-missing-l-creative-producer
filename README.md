# The Missing L — Always Within Reach

**Creative Producer take-home | Satyam Yadav**

A 30-second original spec film for a fictional Fortune 500 customer's around-the-clock WhatsApp support assistant. A father discovers a typo on his daughter's birthday cake order late at night. The AI assistant checks editability, confirms the spelling, and leaves the baker a corrected ticket. The cake at the party is the proof: help is a message away.

## Watch
The public presentation is at https://the-missing-l-animated.bluishsmile32.chatgpt.site

The responsive presentation has both film cuts, eight timed storyboard frames, shot notes, narration, and a simulated chat with alternate customer-support paths. No real messages are sent and no orders are changed.

- Landscape: `dist/film.mp4` — 1920×1080, 30 fps, 30 seconds
- Social: `dist/social.mp4` — 1080×1920, 30 fps, 30 seconds
- Storyboard: `dist/shot0.jpg` through `dist/shot7.jpg`

## Run locally
Open a terminal at the repository root, start `python3 -m http.server 8000 --directory dist`, and open http://localhost:8000.

## Tools / creative approach
OpenAI Codex assisted with concept development, responsive web development, shot timing, motion-graphics coding and QA. OpenAI image generation supplied four original 3D-cartoon assets. Python, Pillow and NumPy create the 2.5D camera movements, perspective phone rotation, animated chat and the title reveal; Kokoro ONNX (Michael) supplied narration, and FFmpeg mixed and encoded the two cuts. The score is original and synthesized in Python.

The animation is an illustrated motion treatment, not a fully rigged 3D character film. The bakery, order and interface are fictional.

## Reproduce
Rendering scripts and the final mixed soundtrack are included under `source/`. The raw illustration PNGs, ONNX weights and temporary recordings are retained in the local production project, not included in this public repository. The published website hosts the high-bitrate Full HD masters; repository film copies are compressed previews for easier distribution. On macOS with Arial/Georgia and FFmpeg installed, use a Python environment containing NumPy and Pillow, then run `python source/render.py landscape portrait`. Use `python source/render.py preview` for just the storyboard.

The narration source uses Kokoro ONNX model/voice assets supplied through KOKORO_MODEL and KOKORO_VOICES environment variables. Generation requires onnxruntime, kokoro-onnx, soundfile, and FFmpeg. Run `python source/music.py` to regenerate the original score.

## Limitations and next iteration
With more time, create a true 3D bakery environment and rig the father and baker, then animate the moment when the baker pipes the final letter L. Before a real launch, verify the ordering-system integration, customer authentication, escalation policy, and brand assets.
