#!/usr/bin/env python3
"""Keep TPOY-FEx resolution selections from restarting the running game."""
from pathlib import Path

path = Path("engine/peanuts-native/android/app/src/main/java/dev/nxnative/android/GameActivity.java")
source = path.read_text(encoding="utf-8")

old = """                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();"""
new = """                                        // Save for the next launch; do not close or restart the running game.
                                        d.dismiss();"""

count = source.count(old)
if count != 2:
    raise SystemExit(f"Expected exactly two resolution restart blocks, found {count}")
source = source.replace(old, new)

path.write_text(source, encoding="utf-8")
print("Both resolution selectors now save without ending the active game.")
