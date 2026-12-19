#!/usr/bin/env python3
"""Keep TPOY-FEx resolution selections from restarting the running game."""
from pathlib import Path

path = Path("engine/peanuts-native/android/app/src/main/java/dev/nxnative/android/GameActivity.java")
source = path.read_text(encoding="utf-8")

replacements = [
    (
        """                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();""",
        """                                        // Save for the next launch; do not close or restart the running game.
                                        d.dismiss();"""
    ),
    (
        """                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();""",
        """                                        // Save for the next launch; do not close or restart the running game.
                                        d.dismiss();"""
    ),
]

for old, new in replacements:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one resolution restart block, found {count}")
    source = source.replace(old, new, 1)

path.write_text(source, encoding="utf-8")
print("Resolution selections now save without ending the active game.")
