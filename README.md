# Nova

A small, free, open-source voice assistant for Windows that can also drive your PC
by voice ("Pilot mode"). Inspired by [OpenUltron](https://github.com/codeWithNitish01/OpenUltron),
but deliberately simplified: push-to-talk instead of a wake word, no desktop
orb/tray app, pure Python.

- 🎙️ **Ask it anything.** Hold a hotkey, speak, get a spoken answer. Speech-to-text
  and text-to-speech both run fully offline on your PC.
- 🖱️ **Pilot mode.** Hold a different hotkey and give it a command ("open Notepad
  and type hello"); it plans the steps with a free LLM and clicks/types them for you.
- 🆓 **Free brain.** Uses free-tier models from [NVIDIA](https://build.nvidia.com)
  or [OpenRouter](https://openrouter.ai) — no credit card needed.
- 🛑 **Safety first.** Confirms before anything that looks risky (buying, sending,
  deleting, installing, paying), refuses to type into password/card fields, and
  aborts instantly if you press **Esc**.

## Requirements

- **Windows 10/11** (Pilot mode's `click_element_by_name` uses Windows UI
  Automation; the voice assistant half also runs on macOS/Linux)
- **Python 3.11–3.13**
- A microphone

## Install

```bash
git clone https://github.com/prashanthreddya0707-cmyk/Nova.git
cd Nova
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Get a free API key

Pick one:

- **OpenRouter** (recommended, easiest): sign in at [openrouter.ai](https://openrouter.ai),
  go to **Keys → Create Key** (starts with `sk-or-`). Browse current free models at
  [openrouter.ai/models?q=free](https://openrouter.ai/models?q=free) — look for one
  ending in `:free`.
- **NVIDIA**: sign in at [build.nvidia.com](https://build.nvidia.com), open a
  Nemotron model page, click **Get API Key** (starts with `nvapi-`).

Then:

```bash
copy .env.example .env   # macOS/Linux: cp .env.example .env
```

Edit `.env` and paste your key in. `.env` is git-ignored, so it's never committed.

## Run it

```bash
python main.py
```

You'll see:

```
Nova is ready.
  ctrl+alt+n  -> ask a question
  ctrl+alt+p  -> give a pilot (PC control) command
  Esc           -> abort a running pilot plan
```

- Press **Ctrl+Alt+N**, speak your question, wait for it to finish listening — Nova
  answers out loud.
- Press **Ctrl+Alt+P**, speak a command like *"open Notepad and type hello world"* —
  Nova plans the steps and runs them, asking first if a step looks risky.
- Press **Esc** any time to stop a running plan immediately.

## How it works

```
 you ──voice──▶ Nova (main.py)
                   │
                   ├──▶ faster-whisper (local)  — speech → text
                   ├──▶ free LLM API (OpenRouter/NVIDIA) — text → reply, or text → action plan
                   ├──▶ pyttsx3 (local)         — reply → speech
                   └──▶ pyautogui / uiautomation — action plan → clicks & keystrokes
```

Pilot mode asks the LLM to return a small JSON plan (`open_app`, `type_text`,
`press_keys`, `click_element_by_name`, `wait`) instead of free-form text, then
executes it step by step in `src/automation.py`.

## Configuration

All settings live in `.env` (see `.env.example`):

| Variable | Meaning |
|---|---|
| `NOVA_PROVIDER` | `openrouter` or `nvidia` |
| `OPENROUTER_API_KEY` / `NVIDIA_API_KEY` | your free key |
| `NOVA_MODELS` | comma-separated list of models to try in order (falls back automatically on rate limit/unavailable) |
| `NOVA_MODEL` | shortcut for a single model, same as `NOVA_MODELS` with one entry |
| `NOVA_LISTEN_SECONDS` | how long to record per press (default 5s) |

Free models come and go — if you see `Error code: 404 ... unavailable for free`
or repeated `429` errors, check [openrouter.ai/models?q=free](https://openrouter.ai/models?q=free)
for what's currently free and update `NOVA_MODELS` with one or more slugs.

## Limitations / what's simplified vs. OpenUltron

- No wake word — push-to-talk only (more reliable, no extra model to download).
- No floating orb / tray app / HUD — terminal only.
- No Voice ID, calendar, Gmail, reminders, or memory yet.
- `click_element_by_name` only works on Windows.

## Roadmap ideas

- [ ] Offline wake word ("Nova, ...")
- [ ] A minimal tray icon
- [ ] Calendar / reminders tools
- [ ] macOS automation backend (AppleScript/Accessibility API)

## License

Apache 2.0 (same as OpenUltron/OpenJarvis, which this project takes inspiration from).
