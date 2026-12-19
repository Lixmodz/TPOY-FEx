#!/usr/bin/env python3
"""Make only 1080p/720p/540p mode changes save without restarting the game."""
from pathlib import Path

path = Path("engine/peanuts-native/android/app/src/main/java/dev/nxnative/android/GameActivity.java")
source = path.read_text(encoding="utf-8")

old = """                                        ScreenMode.set(this, titleId(), selected == 0 ? 0 : 1);
                                        ResScale.set(this, titleId(), selected == 2 ? 3 : 4);
                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();"""
new = """                                        ScreenMode.set(this, titleId(), selected == 0 ? 0 : 1);
                                        ResScale.set(this, titleId(), selected == 2 ? 3 : 4);
                                        // Apply this mode on the next game launch; keep the current session running.
                                        d.dismiss();"""

count = source.count(old)
if count != 1:
    raise SystemExit(f"Expected exactly one 1080p/720p/540p mode block, found {count}")
source = source.replace(old, new, 1)

# Guard: the separate 1x/0.75x resolution selector must remain unchanged.
scale_selector = """                                        dev.nxnative.android.ResScale.set(this, titleId(), selected == 0 ? 4 : 3);
                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();"""
if source.count(scale_selector) != 1:
    raise SystemExit("The separate 1x/0.75x selector was unexpectedly changed.")

path.write_text(source, encoding="utf-8")
print("1080p/720p/540p no longer end the running game; 1x/0.75x remains unchanged.")
