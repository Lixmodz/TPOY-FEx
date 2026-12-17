#!/usr/bin/env python3
"""Apply the first TPOY-FEx UI customizations to the pinned Peanuts Native checkout.

This is deliberately a small, fail-closed patch: it changes only app-update startup
and the quick-panel palette. Runtime, game scanning, keys, firmware, and pack logic
remain upstream and untouched.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "engine" / "peanuts-native"

def replace_once(path: str, old: str, new: str) -> None:
    target = ROOT / path
    text = target.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one match in {path}, found {count}: {old!r}")
    target.write_text(text.replace(old, new, 1), encoding="utf-8")

# No automatic GitHub release check or update prompt when the launcher opens.
replace_once(
    "android/app/src/main/java/dev/nxnative/android/MainActivity.java",
    "        Updater.onStart(this);",
    "        // TPOY-FEx: automatic GitHub release checks are disabled.",
)

# Start the retained right-side in-game panel in a pure black palette.
replace_once(
    "android/app/src/main/java/dev/nxnative/android/SidePanel.java",
    "        sh.setBackgroundColor(0xF0202124);",
    "        sh.setBackgroundColor(0xFF000000); // TPOY-FEx black panel",
)
replace_once(
    "android/app/src/main/java/dev/nxnative/android/SidePanel.java",
    "        tabs.setBackgroundColor(0xFF2D2E31);",
    "        tabs.setBackgroundColor(0xFF000000); // TPOY-FEx black tab strip",
)
replace_once(
    "android/app/src/main/java/dev/nxnative/android/SidePanel.java",
    "    private static final int FOCUS = 0xFFFFD54F;   // the tab bar's selected tab and the focus frame: a banana yellow, dark text on it",
    "    private static final int FOCUS = 0xFFFFFFFF; // TPOY-FEx white focus",
)
replace_once(
    "android/app/src/main/java/dev/nxnative/android/SidePanel.java",
    "            t.setTextColor(on ? 0xFF000000 : 0xFFE8EAED);",
    "            t.setTextColor(0xFFFFFFFF); // TPOY-FEx white labels",
)
replace_once(
    "android/app/src/main/java/dev/nxnative/android/SidePanel.java",
    "            t.setBackgroundColor(on ? FOCUS : 0);",
    "            t.setBackgroundColor(0x00000000); // TPOY-FEx minimal black tabs",
)
replace_once(
    "android/app/src/main/java/dev/nxnative/android/SidePanel.java",
    "        x.setTextColor(0xFFE8EAED);",
    "        x.setTextColor(0xFFFFFFFF); // TPOY-FEx white close label",
)

print("Applied TPOY-FEx startup and in-game panel branding patches.")
