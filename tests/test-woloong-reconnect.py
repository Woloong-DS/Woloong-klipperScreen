#!/usr/bin/env python3
"""Regression guard: KlipperScreen must retry Moonraker long enough for
component-install restarts (KIAUH reloads Moonraker while KSC stays running)."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
screen = ROOT / "screen.py"
text = screen.read_text(encoding="utf-8")
tree = ast.parse(text)
klass = next(n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == "KlipperScreen")
values = {
    node.targets[0].id: ast.literal_eval(node.value)
    for node in klass.body
    if isinstance(node, ast.Assign)
    and len(node.targets) == 1
    and isinstance(node.targets[0], ast.Name)
    and node.targets[0].id in {"MAX_RETRIES", "CONNECT_RETRY_DELAY_SECONDS"}
}
retries = int(values["MAX_RETRIES"])
delay = int(values["CONNECT_RETRY_DELAY_SECONDS"])
window = retries * delay
assert retries > 4, "retry window reverted to the upstream 4 attempts"
assert window >= 60, f"reconnect window too short: {retries}x{delay}s={window}s"
assert "GLib.timeout_add_seconds(self.CONNECT_RETRY_DELAY_SECONDS, action)" in text
print(f"RECONNECT_WINDOW_OK retries={retries} delay={delay}s window={window}s")
