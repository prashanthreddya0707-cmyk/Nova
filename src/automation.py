"""Pilot mode: executes a small, explicit action plan on the PC.

Safety rules, same spirit as OpenUltron's Pilot:
- Anything that looks risky (buying, sending, deleting, installing, paying)
  asks for a typed "y" before it runs.
- Pressing Esc aborts the rest of the plan immediately.
- Never types into a field it can identify as a password field.
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import time

import pyautogui

_RISKY_KEYWORDS = (
    "buy",
    "purchase",
    "pay",
    "checkout",
    "send",
    "delete",
    "remove",
    "uninstall",
    "install",
    "transfer",
    "subscribe",
)

_abort = threading.Event()
_listener_started = False


def start_abort_listener() -> None:
    """Esc aborts the running plan. No-op if `keyboard` can't hook (e.g. no admin)."""
    global _listener_started
    if _listener_started:
        return
    try:
        import keyboard

        keyboard.on_press_key("esc", lambda _: _abort.set())
        _listener_started = True
    except Exception as exc:  # pragma: no cover - environment-dependent
        print(f"[warning] Esc-to-abort not available: {exc}")


def _is_risky(step: dict) -> bool:
    blob = " ".join(str(v) for v in step.get("args", {}).values()).lower()
    return any(word in blob for word in _RISKY_KEYWORDS)


def _looks_like_password_field(name: str) -> bool:
    name = name.lower()
    return any(word in name for word in ("password", "passcode", "pin", "card number", "cvv"))


def _confirm(step: dict) -> bool:
    print(f"\n[confirm needed] about to: {step}")
    answer = input("Proceed? [y/N] ").strip().lower()
    return answer == "y"


def open_app(name: str) -> None:
    if sys.platform == "win32":
        os.startfile(name)  # noqa: S606 - user-directed, confirmed above if risky
    else:
        subprocess.Popen([name])
    time.sleep(1.0)


def type_text(text: str, field_name: str = "") -> None:
    if _looks_like_password_field(field_name) or _looks_like_password_field(text):
        raise RuntimeError("Refusing to type into what looks like a password/card field.")
    pyautogui.typewrite(text, interval=0.02)


def press_keys(keys) -> None:
    if isinstance(keys, str):
        keys = [keys]
    pyautogui.hotkey(*keys)


def click_element_by_name(name: str) -> None:
    if sys.platform != "win32":
        raise RuntimeError("click_element_by_name needs Windows (uiautomation).")
    import uiautomation as auto

    control = auto.Control(searchDepth=12, Name=name)
    if not control.Exists(3, 0.5):
        raise RuntimeError(f"Couldn't find an on-screen element named '{name}'.")
    control.Click()


def wait(seconds: float = 1.0) -> None:
    time.sleep(seconds)


_ACTIONS = {
    "open_app": open_app,
    "type_text": type_text,
    "press_keys": press_keys,
    "click_element_by_name": click_element_by_name,
    "wait": wait,
}


def run_plan(plan: list[dict]) -> None:
    _abort.clear()
    start_abort_listener()
    for step in plan:
        if _abort.is_set():
            print("[aborted: Esc was pressed]")
            return
        action = step.get("action")
        args = step.get("args", {})
        fn = _ACTIONS.get(action)
        if fn is None:
            print(f"[skipping unknown action: {action}]")
            continue
        if _is_risky(step) and not _confirm(step):
            print("[skipped by user]")
            continue
        print(f"-> {action}({args})")
        try:
            fn(**args)
        except Exception as exc:
            print(f"[step failed: {exc}]")
            return
        time.sleep(0.3)
