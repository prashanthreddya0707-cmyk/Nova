"""Offline text-to-speech via the OS's built-in voice (SAPI5 on Windows).

A fresh engine is created per call rather than reused: pyttsx3's SAPI5 driver
on Windows is known to go silent after the first call or two if the same
engine instance is kept alive and reused with runAndWait().
"""

import pyttsx3


def speak(text: str) -> None:
    print(f"Nova: {text}")
    engine = pyttsx3.init()
    try:
        engine.say(text)
        engine.runAndWait()
    finally:
        engine.stop()
