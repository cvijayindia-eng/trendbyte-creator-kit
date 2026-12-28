# TrendByte Creator Kit
Free local, open-source creator starter. Prepare original Tamil/English Shorts plans, draft subtitle files, and crop your own footage into a vertical 1080×1920 MP4. Offline mode is a planning template, not generative AI. Optionally use an already installed local Ollama model for AI draft generation (model quality/licence, CPU/RAM and electricity are separate considerations). It does not download content, reproduce music, scrape people or automatically publish. No external API credentials required. The video output is silent; use your own voiceover in an editor and retime captions to the actual narration before publishing.

## Run
Python 3.10+ and FFmpeg for video editing. Review FFmpeg and optional model licences. Run from this directory:
```sh
python creator.py plan --topic "Project planning" --language ta --audience "Freelancers" --out my-draft
python creator.py render --source my-own-footage.mp4 --out short.mp4 --duration 30 --rights-confirmed
python -m unittest -v
```
For optional local AI pass `--model YOUR_ALREADY_INSTALLED_OLLAMA_MODEL`. The local service must run at 127.0.0.1:11434. No automatic model downloads or paid API calls. Check/edit AI outputs; do not use them as factual sources.

## Publishing and client acquisition
Export original content, verify rights, check subtitles and metadata, obtain review, then use an eligible account's official upload interface/API. Do not publish while any applicable YouTube channel termination is unresolved. GitHub Actions checks the code only; it is not free unlimited video hosting or a production publishing engine. Do not put keys, client data, videos, or credentials in public commits.
Share a genuinely useful demo or free sample on your permitted social accounts, with a clear opt-in request for a project-planning/custom tracker or automation consultation. Do not send bulk cold DMs. Quote separately for agreed scope; keep sample files original. No earnings or reach guarantees.

## Status
Offline templates and guardrail tests are included. Optional local AI integration requires local model setup and separate testing; it is not enabled by default.
