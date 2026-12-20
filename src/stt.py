"""Offline speech-to-text: records a short clip and transcribes it locally."""

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

_model: WhisperModel | None = None


def _get_model() -> WhisperModel:
    global _model
    if _model is None:
        _model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
    return _model


def record(seconds: float = 5.0, samplerate: int = 16000) -> tuple[np.ndarray, int]:
    print(f"[listening for {seconds:.0f}s...]")
    audio = sd.rec(
        int(seconds * samplerate), samplerate=samplerate, channels=1, dtype="float32"
    )
    sd.wait()
    return audio.flatten(), samplerate


def transcribe(audio: np.ndarray, samplerate: int = 16000) -> str:
    model = _get_model()
    segments, _ = model.transcribe(audio, language="en")
    return " ".join(seg.text.strip() for seg in segments).strip()
