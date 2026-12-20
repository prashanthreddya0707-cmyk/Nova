"""Nova: push-to-talk voice assistant + simplified Pilot PC automation.

Run with: python main.py
Press the chat hotkey to ask a question, the pilot hotkey to give a PC command.
Press Esc at any time to abort a running pilot plan.
"""

import os

import keyboard
from dotenv import load_dotenv

from src import assistant, automation, stt, tts

load_dotenv()

CHAT_HOTKEY = "ctrl+alt+n"
PILOT_HOTKEY = "ctrl+alt+p"
LISTEN_SECONDS = float(os.getenv("NOVA_LISTEN_SECONDS", "5"))


def _listen() -> str:
    audio, samplerate = stt.record(seconds=LISTEN_SECONDS)
    text = stt.transcribe(audio, samplerate)
    if text:
        print(f"You said: {text}")
    return text


def handle_chat() -> None:
    text = _listen()
    if not text:
        print("[heard nothing]")
        return
    try:
        reply = assistant.chat_reply(text)
    except Exception as exc:
        tts.speak(f"Sorry, something went wrong: {exc}")
        return
    tts.speak(reply)


def handle_pilot() -> None:
    text = _listen()
    if not text:
        print("[heard nothing]")
        return
    try:
        plan = assistant.pilot_plan(text)
    except Exception as exc:
        tts.speak(f"Sorry, something went wrong: {exc}")
        return
    if not plan:
        tts.speak("I couldn't turn that into steps I can run.")
        return
    automation.run_plan(plan)
    tts.speak("Done.")


def main() -> None:
    automation.start_abort_listener()
    print("Nova is ready.")
    print(f"  {CHAT_HOTKEY}  -> ask a question")
    print(f"  {PILOT_HOTKEY}  -> give a pilot (PC control) command")
    print("  Esc           -> abort a running pilot plan")
    keyboard.add_hotkey(CHAT_HOTKEY, handle_chat)
    keyboard.add_hotkey(PILOT_HOTKEY, handle_pilot)
    keyboard.wait()


if __name__ == "__main__":
    main()
