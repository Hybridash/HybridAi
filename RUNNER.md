# Daily runs on the owner's Mac

Toon Shorts sound best when built on the owner's Mac, because their voices come from VoiceStudio, which only runs there. Since 2026-11-03 the daily Short runs from a local scheduled task here ("HybridAi daily video", 3:54 PM Central); the cloud daily routine is turned off. The weekly video still runs in the cloud.

Layout (already set up, reuse it):
- `~/hybridai-runner/HybridAi`: this repo. Start every run with `git pull`.
- `~/hybridai-runner/venv`: Python 3.12 with the pipeline's packages. Build with `~/hybridai-runner/venv/bin/python pipeline/build.py ...`.
- `~/hybridai-models/kokoro-multi-lang-v1_0`: the fallback voice model.
- Fonts are bundled in `pipeline/fonts/`.

Before building, make sure VoiceStudio is running: `curl -s localhost:3900/engines/tts` should answer. If it doesn't, run `open -a VoiceStudio`, wait about 30 seconds, and check again.
If `open -a VoiceStudio` says it can't find the app (2026-12-10: `/Applications/VoiceStudio.app` is a link to `/Volumes/SharkSeek/MacMoved/VoiceStudio.app`, which no longer exists), start the backend directly: `cd /Volumes/SharkSeek/VoiceStudio/runtime/project && nohup .venv/bin/python backend/main.py > /tmp/voicestudio.log 2>&1 &`. It answers on :3900 in about 1-2 minutes (first a 503 'still starting' while PyTorch loads).

Commits are authored as Hybridash: `git -c user.name=Hybridash -c user.email=286233097+Hybridash@users.noreply.github.com commit ...`, with no AI co-author or attribution lines.

If the venv is missing: `/opt/homebrew/bin/python3.12 -m venv ~/hybridai-runner/venv && ~/hybridai-runner/venv/bin/pip install "sherpa-onnx<2" soundfile numpy pillow`.
