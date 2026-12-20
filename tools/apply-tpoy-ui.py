#!/usr/bin/env python3
"""Apply TPOY-FEx launcher and quick-panel branding to the pinned Peanuts Native source."""
from pathlib import Path
import shutil

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "engine" / "peanuts-native"
background_asset = REPO / "assets" / "tpoy_home_background.png"
if not background_asset.is_file():
    # Keep builds reproducible when the optional renamed home asset has not been uploaded yet.
    background_asset = REPO / "assets" / "sparking_bg.png"
background_target = ROOT / "android/app/src/main/res/drawable-nodpi/tpoy_home_background.png"
loading_background_asset = REPO / "assets" / "tpoy_shader_loading_background.png"
loading_background_target = ROOT / "android/app/src/main/res/drawable-nodpi/tpoy_shader_loading_background.png"
if not background_asset.is_file():
    raise SystemExit(f"Missing launcher background asset: {background_asset}")
background_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(background_asset, background_target)

# TPOY-FEx app identity: use the selected Sparking! ZERO artwork for the launcher
# icon and the app's notification small icons as well.
app_icon_asset = REPO / "assets" / "dragon_ball_sparking_zero.png"
if not app_icon_asset.is_file():
    raise SystemExit(f"Missing app icon asset: {app_icon_asset}")
app_icon_target = ROOT / "android/app/src/main/res/drawable-nodpi/tpoy_app_icon.png"
app_icon_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(app_icon_asset, app_icon_target)
if not loading_background_asset.is_file():
    raise SystemExit(f"Missing shader loading background image: {loading_background_asset}")
loading_background_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(loading_background_asset, loading_background_target)

def replace_once(path: str, old: str, new: str) -> None:
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Expected exactly one match in {path}, found {n}: {old!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

def replace_all_lines_containing(path: str, needle: str, replacement: str) -> None:
    p = ROOT / path
    lines = p.read_text(encoding="utf-8").splitlines()
    hits = [i for i, line in enumerate(lines) if needle in line]
    if not hits:
        raise SystemExit(f"Expected at least one line containing {needle!r} in {path}, found 0")
    for i in hits:
        lines[i] = replacement
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")

def replace_line_containing(path: str, needle: str, replacement: str) -> None:
    p = ROOT / path
    lines = p.read_text(encoding="utf-8").splitlines()
    hits = [i for i, line in enumerate(lines) if needle in line]
    if len(hits) != 1:
        raise SystemExit(f"Expected one line containing {needle!r} in {path}, found {len(hits)}")
    lines[hits[0]] = replacement
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")

def insert_once(path: str, anchor: str, addition: str) -> None:
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    if s.count(anchor) != 1:
        raise SystemExit(f"Expected exactly one insertion anchor in {path}: {anchor!r}")
    p.write_text(s.replace(anchor, addition + anchor, 1), encoding="utf-8")

main = "android/app/src/main/java/dev/nxnative/android/MainActivity.java"
game_copy = "android/app/src/main/java/dev/nxnative/android/GameCopy.java"
side = "android/app/src/main/java/dev/nxnative/android/SidePanel.java"
lib_settings = "android/app/src/main/java/dev/peanuts/ui/LibrarySettings.java"
library = "android/app/src/main/java/dev/peanuts/ui/Library.java"
strings = "android/app/src/main/res/values/strings.xml"

replace_once(main, "        bananas.stopWhenIdle();   // Home stops drawing while nobody uses it (dev.peanuts.ui.Ambient)",
             "        bananas.stopWhenIdle();   // TPOY-FEx keeps the upstream view object but hides its decorative background.\n        frame.setBackgroundColor(0xFF030817);\n        getWindow().setNavigationBarColor(0xFF030817);\n        getWindow().getDecorView().setSystemUiVisibility(getWindow().getDecorView().getSystemUiVisibility() & ~View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);\n        bananas.setVisibility(View.GONE);")
old_home = """    private void buildHome(LinearLayout content) {
        overlayRow = null;
        // PEANUTS begin: one bar at the top right (dev.peanuts.ui.HomeBar): the library's Find, Sort, View and Build all and the app's update
        // (dev.peanuts.ui.Library.headerTools; on a phone held upright the library's are the dock's), then FAQ and Settings. Screens off is on the Builds page, where builds are
        LinearLayout trailing = dev.peanuts.ui.Library.headerTools(this);
        headerButtons(trailing);
        // PEANUTS end
        content.addView(dev.peanuts.ui.Library.homeHeader(Ui.header(this, Ui.badge(this, 44), "Peanuts Native", Prefs.buildId(), trailing)));   // the build identifier under the title (Prefs.buildId, the part of the overlay's build tag after the app's name), so a screenshot of Home names its build; Settings › About has the full tag   // PEANUTS: rebrand; homeHeader: the build line is no focus stop
        dev.peanuts.ui.BottomScreen.home(this, () -> page(true));   // PEANUTS: bottom screen (dev.peanuts.ui.BottomScreen)
        Ondevice.attach(this, content, content.getChildCount());   // a game being prepared and its progress (hidden when there is none)
        fixGap(content, Ui.GAP);
        gameBox = new LinearLayout(this);
        gameBox.setOrientation(LinearLayout.VERTICAL);
        Ui.add(content, gameBox, 16);
        refresh();
    }"""
new_home = """    private void buildHome(LinearLayout content) {
        overlayRow = null;
        android.graphics.Bitmap homeBitmap = android.graphics.BitmapFactory.decodeResource(getResources(), R.drawable.tpoy_home_background);
        android.graphics.drawable.BitmapDrawable homeImage = new android.graphics.drawable.BitmapDrawable(getResources(), homeBitmap) {
            private final android.graphics.RectF dst = new android.graphics.RectF();
            @Override public void draw(android.graphics.Canvas canvas) {
                android.graphics.Rect bounds = getBounds();
                if (homeBitmap == null || bounds.isEmpty()) return;
                float scale = Math.max(bounds.width() / (float) homeBitmap.getWidth(),
                                       bounds.height() / (float) homeBitmap.getHeight());
                float width = homeBitmap.getWidth() * scale;
                float height = homeBitmap.getHeight() * scale;
                float left = bounds.left + (bounds.width() - width) / 2f;
                float top = bounds.top + (bounds.height() - height) / 2f;
                dst.set(left, top, left + width, top + height);
                canvas.drawBitmap(homeBitmap, null, dst, getPaint());
            }
        };
        android.graphics.drawable.ColorDrawable homeShade = new android.graphics.drawable.ColorDrawable(0x44000812);
        content.setBackground(new android.graphics.drawable.LayerDrawable(
                new android.graphics.drawable.Drawable[] {homeImage, homeShade}));
        content.setPadding(dp(22), dp(10), dp(22), dp(12));

        android.widget.ImageView brand = new android.widget.ImageView(this);
        brand.setImageResource(R.drawable.ic_banana);
        brand.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        brand.setAdjustViewBounds(true);
        LinearLayout.LayoutParams brandLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(112));
        brandLp.bottomMargin = dp(12);
        content.addView(brand, brandLp);

        Ondevice.attach(this, content, content.getChildCount());

        LinearLayout actions = new LinearLayout(this);
        actions.setOrientation(LinearLayout.HORIZONTAL);
        actions.setGravity(Gravity.CENTER);
        content.addView(actions, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(94)));

        homeAction(actions, "⚙️  DRIVER", () -> dev.peanuts.ui.DriverActivity.open(this));

        tpoyPlayButton = new Button(this);
        tpoyPlayButton.setText("⚡  JUGAR");
        tpoyPlayButton.setAllCaps(false);
        tpoyPlayButton.setTextSize(20);
        tpoyPlayButton.setTypeface(null, android.graphics.Typeface.BOLD);
        tpoyPlayButton.setTextColor(0xFFFFE7A0);
        tpoyPlayButton.setShadowLayer(dp(8), 0, 0, 0xFFFFB300);
        tpoyPlayButton.setOnClickListener(v -> dev.peanuts.ui.Library.playLatestReady(this));
        styleTPOYHomeButton(tpoyPlayButton, true);
        LinearLayout.LayoutParams playLp = new LinearLayout.LayoutParams(0, dp(78), 1f);
        playLp.setMargins(dp(8), 0, dp(8), 0);
        actions.addView(tpoyPlayButton, playLp);
        homeAction(actions, "🎮  GAME", this::addGame);

        refreshTpoyPlayButton();
        dev.peanuts.ui.Library.setTPOYBuildReadyListener(() -> runOnUiThread(this::refreshTpoyPlayButton));

        gameBox = new LinearLayout(this);
        gameBox.setOrientation(LinearLayout.VERTICAL);
        gameBox.setVisibility(View.GONE);
        content.addView(gameBox, new LinearLayout.LayoutParams(0, 0));
        refresh();
    }"""
replace_once(main, old_home, new_home)

# TPOY-FEx: a compact Bilinear / SGSR chooser backed by Peanuts Native's GameUpscaler.
upscaler = "android/app/src/main/java/dev/nxnative/android/GameUpscaler.java"
insert_once(upscaler,
    "    private GameUpscaler() {}",
    """    /** TPOY-FEx: expose only Bilinear and SGSR, using the original live Peanuts Native controls. */
    static void showTPOYPicker(android.app.Activity a, String titleId) {
        int current = mode(a, titleId);
        if (!ownMode(a, titleId) || (current != 1 && current != 4)) {
            mode(a, titleId, 1);   // no saved choice or unsupported previous mode: default to Bilinear
            current = 1;
        }
        android.widget.LinearLayout box = new android.widget.LinearLayout(a);
        box.setOrientation(android.widget.LinearLayout.VERTICAL);
        int pad = Math.round(18 * a.getResources().getDisplayMetrics().density);
        box.setPadding(pad, pad, pad, pad);
        box.setBackgroundColor(0xFF000000);
        android.widget.RadioGroup choices = new android.widget.RadioGroup(a);
        choices.setOrientation(android.widget.RadioGroup.VERTICAL);
        String[] labels = {"Bilinear", "SGSR"};
        int[] nativeModes = {1, 4};
        for (int i = 0; i < labels.length; i++) {
            android.widget.RadioButton option = new android.widget.RadioButton(a);
            option.setId(7100 + i);
            option.setText(labels[i]);
            option.setTextColor(0xFFFFD54F);
            option.setButtonTintList(android.content.res.ColorStateList.valueOf(0xFFFFD54F));
            option.setTextSize(17);
            option.setPadding(0, pad / 3, 0, pad / 3);
            choices.addView(option);
            if (current == nativeModes[i]) option.setChecked(true);
        }
        box.addView(choices);
        android.app.AlertDialog dialog = new android.app.AlertDialog.Builder(a)
                .setTitle("Upscaler")
                .setView(box)
                .setNegativeButton("Cancelar", null)
                .create();
        dialog.setOnShowListener(ignored -> {
            android.view.Window w = dialog.getWindow();
            if (w != null) {
                w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
                w.setLayout(Math.round(290 * a.getResources().getDisplayMetrics().density), -2);
            }
            android.widget.TextView title = dialog.findViewById(a.getResources().getIdentifier("alertTitle", "id", "android"));
            if (title != null) title.setTextColor(0xFFFFD54F);
            android.widget.Button cancel = dialog.getButton(android.app.AlertDialog.BUTTON_NEGATIVE);
            if (cancel != null) cancel.setTextColor(0xFFFFD54F);
        });
        choices.setOnCheckedChangeListener((group, id) -> {
            if (id == 7100 || id == 7101) {
                mode(a, titleId, nativeModes[id - 7100]);
                dialog.dismiss();
            }
        });
        dialog.show();
    }""")
replace_once(upscaler, "    static final int MODE_DEFAULT = 4;", "    static final int MODE_DEFAULT = 1;   // TPOY-FEx: Bilinear is the default")

# TPOY-FEx: no photo picker button on the home screen.

replace_once(lib_settings,
    """        Sheet.Body box = new Sheet.Body(a);
        AlertDialog[] d = new AlertDialog[1];
        box.text("Pick the folder your firmware is extracted into, or a firmware .zip (its NCA files flat inside, stored or deflated).");
        box.text(KEYS_FIRMWARE_GUIDANCE);
        box.row(new PUi.Setting(a, "📁", "Folder", v -> { d[0].dismiss(); pickFolder(a, REQ_FIRMWARE, "Pick your firmware folder"); }).chevron(a).view);
        box.row(new PUi.Setting(a, "🗜️", "Zip file", v -> { d[0].dismiss(); pickFile(a, REQ_FIRMWARE_ZIP, "Pick your firmware zip", "application/zip"); }).chevron(a).view);
        d[0] = PUi.sheet(a, "Firmware", box).setPositiveButton("Cancel", null).show();""",
    """        Sheet.Body box = new Sheet.Body(a);
        AlertDialog[] d = new AlertDialog[1];
        // TPOY-FEx: compact choices only; preserve the original folder and ZIP pickers.
        box.row(new PUi.Setting(a, "📁", "Folder", v -> { d[0].dismiss(); pickFolder(a, REQ_FIRMWARE, "Pick your firmware folder"); }).chevron(a).view);
        box.row(new PUi.Setting(a, "🗜️", "Zip", v -> { d[0].dismiss(); pickFile(a, REQ_FIRMWARE_ZIP, "Pick your firmware zip", "application/zip"); }).chevron(a).view);
        d[0] = PUi.sheet(a, "Firmware", box).setPositiveButton("Cancel", null).show();
        styleTpoyFirmwareDialog(a, d[0]);""")
insert_once(lib_settings,
    "    static void pickFirmwareSource(Activity a) {",
    """    private static void styleTpoyFirmwareDialog(Activity a, AlertDialog d) {
        if (d == null) return;
        android.view.Window w = d.getWindow();
        if (w != null) {
            w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.WHITE));
            int width = a.getResources().getDisplayMetrics().widthPixels - (int)(a.getResources().getDisplayMetrics().density * 72);
            w.setLayout(Math.max(240, width), android.view.ViewGroup.LayoutParams.WRAP_CONTENT);
        }
        android.view.View decor = d.getWindow() == null ? null : d.getWindow().getDecorView();
        if (decor != null) styleTpoyFirmwareView(decor, a);
        for (int which : new int[] {AlertDialog.BUTTON_POSITIVE, AlertDialog.BUTTON_NEGATIVE, AlertDialog.BUTTON_NEUTRAL}) {
            android.widget.Button b = d.getButton(which);
            if (b != null) b.setTextColor(android.graphics.Color.BLACK);
        }
    }

    private static void styleTpoyFirmwareView(android.view.View v, Activity a) {
        v.setBackgroundColor(android.graphics.Color.WHITE);
        if (v instanceof android.widget.TextView) {
            android.widget.TextView t = (android.widget.TextView) v;
            t.setTextColor(android.graphics.Color.BLACK);
            if (t.getTextSize() > 18 * a.getResources().getDisplayMetrics().scaledDensity)
                t.setTextSize(18);
        }
        if (v instanceof android.view.ViewGroup) {
            android.view.ViewGroup g = (android.view.ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) styleTpoyFirmwareView(g.getChildAt(i), a);
        }
    }

""")
insert_once(lib_settings, "    static void pickFirmwareSource(Activity a) {", "    public static void pickFirmware(Activity a) { pickFirmwareSource(a); }\n\n")
insert_once(library, "    static void buildAll(Activity a) {", "    public static void buildAllFromLauncher(Activity a) { buildAll(a); }\n\n")
insert_once(library,
    "    private static Build build;",
    """    private static final String TPOY_ONLY_TITLE_ID = "01006A800016E000";
    private static final String TPOY_PREFS = "tpoy_fex_launcher";
    private static final String TPOY_LAST_READY_ID = "last_ready_title_id";
    private static Runnable tpoyBuildReadyListener;
    private static String tpoyPendingAutoLaunchId;
    private static void queueTPOYAutoLaunch(Activity activity, String titleId) {
        if (activity == null || titleId == null || titleId.isEmpty()) return;
        tpoyPendingAutoLaunchId = titleId;
        Library l = current;
        if (l != null && l.a == activity && !l.scanning) l.autoLaunchTPOYReady();
    }
    private void autoLaunchTPOYReady() {
        String id = tpoyPendingAutoLaunchId;
        if (id == null || current != this || !inFront) return;
        for (Row r : rows()) {
            if (id.equalsIgnoreCase(r.id()) && r.status() == READY && r.game != null) {
                tpoyPendingAutoLaunchId = null;
                play(r);
                return;
            }
        }
    }
    private static void saveTPOYReady(Context context, String titleId) {
        if (context != null && titleId != null && !titleId.isEmpty())
            context.getSharedPreferences(TPOY_PREFS, Context.MODE_PRIVATE).edit().putString(TPOY_LAST_READY_ID, titleId).apply();
    }
    private static String savedTPOYReady(Context context) {
        return context.getSharedPreferences(TPOY_PREFS, Context.MODE_PRIVATE).getString(TPOY_LAST_READY_ID, null);
    }
    public static boolean hasTPOYReadyGame() {
        Library l = current;
        if (l == null) return false;
        String id = savedTPOYReady(l.a);
        for (Row r : l.rows()) {
            if (r.status() != READY || r.game == null) continue;
            if (id == null || id.equalsIgnoreCase(r.id())) return true;
        }
        // A game prepared by an earlier app build may not have a saved TPOY ID yet.
        for (Row r : l.rows()) if (r.status() == READY && r.game != null) return true;
        return false;
    }
    private static void notifyTPOYReadyIfAvailable() {
        if (tpoyBuildReadyListener != null && hasTPOYReadyGame()) tpoyBuildReadyListener.run();
    }
    public static void setTPOYBuildReadyListener(Runnable listener) {
        tpoyBuildReadyListener = listener;
        if (listener != null) notifyTPOYReadyIfAvailable();
    }
    public static void playLatestReady(Activity a) {
        Library l = current;
        if (l == null || l.a != a) {
            Toasts.makeText(a, "Abre la pantalla principal e inténtalo de nuevo.", Toast.LENGTH_SHORT).show();
            return;
        }
        String id = savedTPOYReady(a);
        List<Row> readyRows = l.rows();
        if (id != null) {
            for (Row r : readyRows) {
                if (id.equalsIgnoreCase(r.id()) && r.status() == READY && r.game != null) {
                    l.play(r);
                    return;
                }
            }
        }
        // Fallback: let the button launch a game that was already prepared before TPOY-FEx stored its last-ready ID.
        for (int i = readyRows.size() - 1; i >= 0; i--) {
            Row r = readyRows.get(i);
            if (r.status() == READY && r.game != null) {
                saveTPOYReady(a, r.id());
                l.play(r);
                return;
            }
        }
        Toasts.makeText(a, "El juego aún no aparece como listo. Actualizando la biblioteca…", Toast.LENGTH_LONG).show();
        l.scan();
    }

""")
replace_once(library,
    "                if (inFront) { Haptics.play(anchor(), Haptics.Word.DONE); popReady = b.titleId; popReadyAt = android.os.SystemClock.uptimeMillis(); }",
    "                if (inFront) Haptics.play(anchor(), Haptics.Word.DONE); popReady = b.titleId; popReadyAt = android.os.SystemClock.uptimeMillis();")
replace_once(library,
    "            pushBuild();\n        }\n    }; }",
    """            if (ok) {
                saveTPOYReady(a, b.titleId);
                // TPOY-FEx: queue the exact game; the library scan launches it once it is READY.
                queueTPOYAutoLaunch(a, b.titleId);
                if (tpoyBuildReadyListener != null) tpoyBuildReadyListener.run();
            }
            pushBuild();
        }
    }; }""")
replace_once(library,
    """    private void tools(List<Row> rows, boolean any) {
        boolean docked = docked(), several = rows.size() > 1, canBuildAll = any && offersBuildAll(rows);
        if (headerTools != null) headerTools.show(a, find, view, HomeViews.tools(any && !docked, several, !find.isEmpty(), canBuildAll));
        FrameLayout f = frame();
        HomeDock d = docked && any && f != null ? HomeDock.in(f) : HomeDock.of(f);
        if (d == null) return;
        if (d != dockOwner) {   // a new page, a new dock: its own buttons
            dockOwner = d;
            dockTools = new Tools(a, true);
            d.buttons(dockTools.find, dockTools.sort, dockTools.view, dockTools.buildAll);
        }
        d.shown(docked && any);
        if (docked && any) { dockTools.show(a, find, view, HomeViews.tools(true, several, !find.isEmpty(), canBuildAll)); d.follow(page()); }
    }""",
    """    private void tools(List<Row> rows, boolean any) {
        // TPOY-FEx: hide original Find/Sort/View/Build all dock.
        if (headerTools != null) headerTools.show(a, find, view, HomeViews.tools(false, false, false, false));
        FrameLayout f = frame();
        HomeDock d = HomeDock.of(f);
        if (d != null) d.shown(false);
    }""")
replace_once(main,
    """    private void addWithoutAccess() {
        new dev.peanuts.ui.Sheet(this).setTitle("Add game: your dump is…")
                .setItems(new String[] {"A .nup or .nsp file (used where it is)", "A dump folder (copied into the app: a folder needs All files access to be read where it is)",
                        "Allow All files access"}, (d, w) -> {
                    if (w == 0) pickNupHere();
                    else if (w == 1) { dev.peanuts.ui.Toasts.makeText(this, "Pick your dump folder (with base/, and updates/ if any)", Toast.LENGTH_LONG).show(); GameCopy.pickTree(this); }
                    else openAccessSettings();
                })
                .setNegativeButton("Cancel", null).show();
    }""",
    """    private void addWithoutAccess() {
        android.app.AlertDialog dialog = new dev.peanuts.ui.Sheet(this)
                .setTitle(null)
                .setAdapter(new android.widget.ArrayAdapter<String>(this, android.R.layout.simple_list_item_1,
                        new String[] {".nup"}) {
                    @Override public android.view.View getView(int position, android.view.View convertView, android.view.ViewGroup parent) {
                        android.widget.TextView item = (android.widget.TextView) super.getView(position, convertView, parent);
                        item.setTextColor(0xFFFFD54F);
                        item.setBackgroundColor(android.graphics.Color.BLACK);
                        item.setPadding(48, 32, 32, 32);
                        return item;
                    }
                }, (d, w) -> pickNupHere())
                .setNegativeButton("Cancelar", null).show();
        // TPOY-FEx: black compact picker with yellow text and only two choices.
        android.view.Window window = dialog.getWindow();
        if (window != null) window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.BLACK));
        styleTpoyChoice(dialog.getWindow() == null ? null : dialog.getWindow().getDecorView());
        for (int which : new int[] {android.app.AlertDialog.BUTTON_NEGATIVE, android.app.AlertDialog.BUTTON_POSITIVE, android.app.AlertDialog.BUTTON_NEUTRAL}) {
            android.widget.Button button = dialog.getButton(which);
            if (button != null) button.setTextColor(0xFFFFD54F);
        }
    }

    private void styleTpoyChoice(android.view.View view) {
        if (view == null) return;
        view.setBackgroundColor(android.graphics.Color.BLACK);
        if (view instanceof android.widget.TextView) ((android.widget.TextView) view).setTextColor(0xFFFFD54F);
        if (view instanceof android.view.ViewGroup) {
            android.view.ViewGroup group = (android.view.ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) styleTpoyChoice(group.getChildAt(i));
        }
    }""")
replace_once(main, "        Updater.onStart(this);", "        // TPOY-FEx: automatic GitHub release checks are disabled.")
replace_once(side, "        sh.setBackgroundColor(0xF0202124);", "        sh.setBackgroundColor(0xFF000000); // TPOY-FEx black panel")
replace_once(side, "        tabs.setBackgroundColor(0xFF2D2E31);", "        tabs.setBackgroundColor(0xFF000000); // TPOY-FEx black tab strip")
replace_once(side, "    private static final int FOCUS = 0xFFFFD54F;", "    private static final int FOCUS = 0xFFFFFFFF; // TPOY-FEx white focus")
replace_once(side, "            t.setTextColor(on ? 0xFF000000 : 0xFFE8EAED);", "            t.setTextColor(0xFFFFFFFF); // TPOY-FEx white labels")
replace_once(side, "            t.setBackgroundColor(on ? FOCUS : 0);", "            t.setBackgroundColor(0x00000000); // TPOY-FEx minimal black tabs")
replace_once(side, "        x.setTextColor(0xFFE8EAED);", "        x.setTextColor(0xFFFFFFFF); // TPOY-FEx white close label")
driver_activity = "android/app/src/main/java/dev/peanuts/ui/DriverActivity.java"
replace_once(driver_activity,
    """        PUi.add(content, PUi.body(this, "System is the phone's own driver. A custom one can make a game run faster or look right, and another game worse. "
                + (gameTitleId != null ? "Your choice applies to this game on its next start." : "Your choice applies to games using the app default.")), 4);""",
    "        // TPOY-FEx: concise driver screen.")
replace_once(driver_activity,
    '        PUi.add(content, PUi.section(this, "On this phone"), PUi.SECTION_GAP);',
    '        // TPOY-FEx: remove decorative section heading.')
replace_once(driver_activity,
    """        PUi.add(content, PUi.section(this, "Add a driver"), PUi.SECTION_GAP);
        String family = DriverMatch.family(gpu);
        if (gpu != null) PUi.add(content, PUi.small(this, "This phone's GPU is " + gpu + ". "
                + (family == null ? "Check each release's supported GPUs."
                : family.equals(DriverMatch.MALI) ? MaliDriver.hint()
                : "Look for drivers made for Adreno " + family + ".")), 8);
        LinearLayout sources = PUi.add(content, PUi.listCard(this), 8);
        String[][] all = new String[0][];
        try { all = DriverPort.sources(); } catch (ReflectiveOperationException | RuntimeException e) { Log.w(TAG, "driver sources: " + e); }
        View focus = null;
        for (String[] s : all) {
            String about = ABOUT.get(s[0]);
            LinearLayout r = row(s[1], (about != null ? about + "\\n" : "") + "github.com/" + s[0], v -> openSource(s));
            r.addView(chevron());
            sources.addView(r);
            if (s[0].equals(focusSource)) focus = r;
        }

        PUi.add(content, PUi.section(this, "From a file"), PUi.SECTION_GAP);
        LinearLayout files = PUi.add(content, PUi.listCard(this), 8);
        List<File> zips = new ArrayList<>();
        try { zips = DriverPort.zips(this); } catch (ReflectiveOperationException | RuntimeException e) { Log.w(TAG, "driver zips: " + e); }
        for (File z : zips) {
            LinearLayout r = row(z.getName(), "In the app's driver folder.", null);
            Button b = PUi.button(this, "Install", PUi.Kind.TONAL, v -> installFile(z.getName(), () -> DriverPort.install(this, z)));
            b.setEnabled(!installing);
            r.addView(b);
            files.addView(r);
        }
        LinearLayout pick = row("Pick a zip file", "A driver zip with its meta.json, from anywhere on the phone.", v -> pickZip());
        pick.addView(chevron());
        files.addView(pick);""",
    """        // TPOY-FEx: retain only the local ZIP picker; omit online source catalog and explanations.
        LinearLayout files = PUi.add(content, PUi.listCard(this), 8);
        LinearLayout pick = row("Seleccionar ZIP", "", v -> pickZip());
        pick.addView(chevron());
        files.addView(pick);""")
replace_once(driver_activity,
    "        if (focus != null) { View f = focus; f.post(f::requestFocus); focusSource = null; }",
    "        // TPOY-FEx: no remote source list.")
replace_once(driver_activity,
    "        frame.addView(new BananaBackgroundView(this), new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));",
    "        frame.setBackgroundColor(Color.BLACK);")
replace_once(driver_activity,
    "        if (source == null) main(); else sourcePage();",
    """        if (source == null) main(); else sourcePage();
        styleTpoyDriverPage();""")
insert_once(driver_activity, "    private void render() {",
    """    private void styleTpoyDriverPage() {
        content.setBackgroundColor(Color.BLACK);
        styleTpoyDriverTree(content);
    }
    private void styleTpoyDriverTree(View view) {
        if (view instanceof TextView) ((TextView) view).setTextColor(0xFFFFD54F);
        if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) styleTpoyDriverTree(group.getChildAt(i));
        }
        view.setBackgroundColor(Color.BLACK);
    }

""")
replace_once(driver_activity,
    """        Haptics.quiet(150);
        render();
    }

    private void remove(DriverPort.Driver d) {""",
    """        Haptics.quiet(150);
        if (gameTitleId != null) { setResult(RESULT_OK); finish(); return; }
        render();
    }

    private void remove(DriverPort.Driver d) {""")
replace_once(driver_activity,
    """            ui.post(() -> { fileResult = m; fileFailed = f; installFinished(); });""",
    """            ui.post(() -> {
                fileResult = m; fileFailed = f;
                if (!f && gameTitleId != null) { setResult(RESULT_OK); finish(); return; }
                installFinished();
            });""")
# TPOY-FEx: the in-game Shader entry uses a compact floating driver manager.
replace_once(driver_activity,
    """    public static void openForGame(Activity a, String titleId, String gameName) {
        Intent intent = new Intent(a, DriverActivity.class).putExtra("title_id", titleId).putExtra("game_name", gameName);
        a.startActivityForResult(intent, REQUEST_GAME);
    }""",
    """    public static void openForGame(Activity a, String titleId, String gameName) {
        Intent intent = new Intent(a, DriverActivity.class).putExtra("title_id", titleId).putExtra("game_name", gameName);
        a.startActivityForResult(intent, REQUEST_GAME);
    }

    public static void openForGameDialog(Activity a, String titleId, String gameName) {
        Intent intent = new Intent();
        intent.setClassName(a, a.getPackageName() + ".DriverDialog");
        intent.putExtra("title_id", titleId).putExtra("game_name", gameName).putExtra("tpoy_compact_dialog", true);
        a.startActivityForResult(intent, REQUEST_GAME);
    }""")
replace_once(driver_activity,
    """        setContentView(frame);
        content = PUi.page(this, frame, 760);""",
    """        setContentView(frame);
        if (getIntent().getBooleanExtra("tpoy_compact_dialog", false)) {
            android.view.Window window = getWindow();
            window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.BLACK));
            int density = getResources().getDisplayMetrics().densityDpi;
            int width = Math.min(Math.round(360f * density / 160f), getResources().getDisplayMetrics().widthPixels - Math.round(32f * density / 160f));
            int height = Math.min(Math.round(560f * density / 160f), Math.round(getResources().getDisplayMetrics().heightPixels * 0.68f));
            window.setLayout(Math.max(240, width), Math.max(320, height));
        }
        content = PUi.page(this, frame, 760);""")

setup_page = "android/app/src/main/java/dev/peanuts/ui/SetupPage.java"
replace_once(setup_page,
    "    static boolean needed(Activity a) {",
    """    static boolean needed(Activity a) {
        // TPOY-FEx: bypass Peanuts Native first-run wizard; launch straight into the custom home.
        PeanutsPrefs.setupDone(a, true);
        return false;
    }

    private static boolean legacyNeeded(Activity a) {""")

game = "android/app/src/main/java/dev/nxnative/android/GameActivity.java"
replace_once(game, "        controls.openSettings = panel::open;", "        controls.openSettings = () -> {}; // TPOY-FEx: in-game swipe menus disabled")
replace_once(game, "        controls.onHome = () -> InGamePanel.toggle(this, false);   // the on-screen Home: the game menu, as a controller's Home opens it", "        controls.onHome = () -> {}; // TPOY-FEx: no in-game menu")
replace_once(game, "        root.addView(handle, root.indexOfChild(panel), new FrameLayout.LayoutParams(Math.round(20 * dp), Math.round(140 * dp), Gravity.END | Gravity.TOP));", "        // TPOY-FEx: right-edge swipe handle removed.")
replace_once(game, "        InGamePanel.attach(this, root, panel);   // PEANUTS: the game menu at the left (dev.peanuts.ingame.GameMenu) and its swipe in from the left edge", "        // TPOY-FEx: left-edge game menu and swipe gesture removed.")
replace_once(game, "        panelHint(root);", "        // TPOY-FEx: no hint for disabled in-game menus.")
replace_once(side, "    void open() {", "    void open() {\n        // TPOY-FEx: disable the right-side in-game quick menu entirely.\n        if (Boolean.TRUE.equals(Boolean.TRUE)) return;")
replace_once(strings, "<resources>", '<resources>\n    <string name="app_name">Super Smash Bros. Ultimate</string>')
# Use the requested standalone Android package ID for this game build.
gradle = "android/app/build.gradle"
replace_once(gradle, 'applicationId nxApp ? "dev.nxnative.android.$nxAppId" : \'dev.nxnative.android\'   // PEANUTS: nxAppId', 'applicationId nxApp ? "com.lixmodz.smashultimate" : \'dev.nxnative.android\'   // TPOY-FEx: standalone game package ID')

copy = "android/app/src/main/java/dev/nxnative/android/GameCopy.java"
replace_once(copy,
    'TextView t = Ui.small(a, "Reading the list of files…");',
    'TextView t = Ui.small(a, "Leyendo la lista de archivos…");')
replace_once(copy,
    'AlertDialog d = Ui.sheet(a, "Copy into the app", t).setNegativeButton("Stop", (x, w) -> cancel[0] = true).setCancelable(false).show();',
    'AlertDialog d = Ui.sheet(a, "Copiando", t).setNegativeButton("Cancelar", (x, w) -> cancel[0] = true).setCancelable(false).show();\n        tpoyWhiteCopyDialog(d, t);')
replace_once(copy,
    '                + "\\n\\nKeep the app open. The copy goes to the app\'s own storage, so it needs no All files access.";',
    '                ;')
insert_once(copy,
    '    private static final class Item {',
    """    // TPOY-FEx: compact white copy-progress dialog with black text.
    private static void tpoyWhiteCopyDialog(AlertDialog dialog, TextView progress) {
        if (progress != null) progress.setTextColor(android.graphics.Color.BLACK);
        android.view.Window window = dialog.getWindow();
        if (window == null) return;
        window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.WHITE));
        android.view.View decor = window.getDecorView();
        tpoyWhiteCopyView(decor);
        for (int which : new int[] {AlertDialog.BUTTON_NEGATIVE, AlertDialog.BUTTON_POSITIVE, AlertDialog.BUTTON_NEUTRAL}) {
            android.widget.Button button = dialog.getButton(which);
            if (button != null) button.setTextColor(android.graphics.Color.BLACK);
        }
    }
    private static void tpoyWhiteCopyView(android.view.View view) {
        if (view instanceof android.widget.TextView) ((android.widget.TextView) view).setTextColor(android.graphics.Color.BLACK);
        if (view instanceof android.view.ViewGroup) {
            android.view.ViewGroup group = (android.view.ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) tpoyWhiteCopyView(group.getChildAt(i));
        }
    }

""")


prepare_dialog = "android/app/src/ondevice/java/dev/nxnative/android/Ondevice.java"
replace_once(prepare_dialog,
    """            d[0] = Ui.sheet(a, "Prepare " + prof.name + "?", box).setPositiveButton("Prepare", (x, w) -> go.run()).setNegativeButton("Cancel", null).show();""",
    """            // TPOY-FEx: compact black confirmation; retain upstream pack selection and build flow.
            box.removeAllViews();
            AlertDialog prepDialog = Ui.sheet(a, "Preparar " + prof.name + "?", box)
                    .setPositiveButton("Preparar", (x, w) -> go.run())
                    .setNegativeButton("Cancelar", null).create();
            prepDialog.setOnShowListener(shown -> {
                android.view.Window window = prepDialog.getWindow();
                if (window != null) {
                    window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
                    window.setLayout(Math.min((int)(a.getResources().getDisplayMetrics().density * 300),
                            a.getResources().getDisplayMetrics().widthPixels - (int)(a.getResources().getDisplayMetrics().density * 48)),
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT);
                }
                for (int which : new int[] {AlertDialog.BUTTON_POSITIVE, AlertDialog.BUTTON_NEGATIVE}) {
                    android.widget.Button action = prepDialog.getButton(which);
                    if (action != null) action.setTextColor(0xFFFFD54F);
                }
            });
            prepDialog.show();""")


replace_once(library,
    "                if (box != null && box.isAttachedToWindow()) refresh.run(); else render();   // upstream's list again too (Prepare and the add above put games into it)",
    "                if (box != null && box.isAttachedToWindow()) refresh.run(); else render();   // upstream's list again too (Prepare and the add above put games into it)\n                notifyTPOYReadyIfAvailable();\n                autoLaunchTPOYReady();")

print("Applied TPOY-FEx launcher, branding, and in-game panel patches.")


# TPOY-FEx: replace the upstream Games grid with tappable cover/name-only cards.
replace_once(main,
    "    private LinearLayout gameBox;   // the game cards (refresh)",
    "    private LinearLayout gameBox;   // visible TPOY-FEx cover/name launcher\n    private LinearLayout engineGameBox;   // hidden upstream game model\n    private Button tpoyPlayButton;   // TPOY-FEx Play action")
replace_once(main,
    """        gameBox.setOrientation(LinearLayout.VERTICAL);
        gameBox.setVisibility(View.GONE);
        content.addView(gameBox, new LinearLayout.LayoutParams(0, 0));
        refresh();""",
    """        gameBox.setOrientation(LinearLayout.VERTICAL);
        Ui.add(content, gameBox, 16);
        engineGameBox = new LinearLayout(this);
        engineGameBox.setOrientation(LinearLayout.VERTICAL);
        engineGameBox.setVisibility(View.GONE);
        content.addView(engineGameBox, new LinearLayout.LayoutParams(0, 0));
        refresh();""")
insert_once(main,
    "    private int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }",
    """    private void styleTPOYDialogView(View view) {
        if (view instanceof android.widget.TextView) ((android.widget.TextView) view).setTextColor(0xFFFFD54F);
        if (view instanceof android.view.ViewGroup) {
            android.view.ViewGroup group = (android.view.ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) styleTPOYDialogView(group.getChildAt(i));
        }
    }

""")
insert_once(main,
    "    private int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }",
    """    private void openTPOYUpscaler() {
        final List<Game> installed = new ArrayList<>(games);
        if (installed.isEmpty()) {
            Toast.makeText(this, "Primero agrega un juego.", Toast.LENGTH_LONG).show();
            return;
        }
        if (installed.size() == 1) {
            GameUpscaler.showTPOYPicker(this, installed.get(0).titleId);
            return;
        }
        String[] names = new String[installed.size()];
        for (int i = 0; i < installed.size(); i++) names[i] = installed.get(i).name;
        new AlertDialog.Builder(this).setTitle("Upscaler · Selecciona un juego")
                .setItems(names, (d, index) -> GameUpscaler.showTPOYPicker(this, installed.get(index).titleId))
                .setNegativeButton("Cancelar", null).show();
    }

    private void homeAction(LinearLayout content, String label, Runnable action) {
        Button button = new Button(this);
        button.setText(label);
        button.setAllCaps(false);
        button.setTextColor(0xFFF4F8FF);
        button.setTextSize(17);
        button.setTypeface(null, android.graphics.Typeface.BOLD);
        button.setShadowLayer(dp(5), 0, 0, 0xFF00D9FF);
        styleTPOYHomeButton(button, false);
        button.setOnClickListener(v -> action.run());
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, dp(78), 1f);
        lp.setMargins(dp(8), 0, dp(8), 0);
        content.addView(button, lp);
    }

    private void styleTPOYHomeButton(Button button, boolean mainAction) {
        float radius = dp(13);
        android.graphics.drawable.GradientDrawable normal = new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                new int[] {0xFF123B58, 0xFF071B35, 0xFF102B49});
        normal.setCornerRadius(radius);
        normal.setStroke(dp(2), 0xFF43E8FF);
        android.graphics.drawable.GradientDrawable pressed = new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                new int[] {0xFFFFF1A8, 0xFFFFB300, 0xFFFF7A00});
        pressed.setCornerRadius(radius);
        pressed.setStroke(dp(3), 0xFFFFE66D);
        android.graphics.drawable.StateListDrawable states = new android.graphics.drawable.StateListDrawable();
        states.addState(new int[] {android.R.attr.state_pressed}, pressed);
        states.addState(new int[] {android.R.attr.state_focused}, pressed);
        states.addState(new int[] {}, normal);
        android.graphics.drawable.RippleDrawable ripple = new android.graphics.drawable.RippleDrawable(
                android.content.res.ColorStateList.valueOf(0xAAFFD54F), states, null);
        button.setBackground(ripple);
        button.setPadding(dp(14), dp(8), dp(14), dp(8));
        button.setElevation(dp(mainAction ? 12 : 7));
        button.setMinHeight(dp(mainAction ? 76 : 74));
        button.setOnTouchListener((v, event) -> {
            if (event.getAction() == android.view.MotionEvent.ACTION_DOWN) {
                v.animate().scaleX(0.975f).scaleY(0.975f).translationZ(dp(3)).setDuration(90).start();
            } else if (event.getAction() == android.view.MotionEvent.ACTION_UP
                    || event.getAction() == android.view.MotionEvent.ACTION_CANCEL) {
                v.animate().scaleX(1f).scaleY(1f).translationZ(0).setDuration(150).start();
            }
            return false;
        });
    }

    private void refreshTpoyPlayButton() {
        if (tpoyPlayButton == null) return;
        tpoyPlayButton.setEnabled(!games.isEmpty());
        tpoyPlayButton.setAlpha(games.isEmpty() ? 0.45f : 1f);
    }

""")
replace_once(main, "        games.addAll(Game.load(this));",
             "        games.addAll(Game.load(this));\n        refreshTpoyPlayButton();")
replace_once(main, "        if (gameBox == null) return;", "        if (gameBox == null || engineGameBox == null) return;")
replace_once(main,
    """        gameBox.removeAllViews();
        dev.peanuts.ui.Library.fill(this, gameBox, games, Ondevice.cardView(), Ondevice::shows, this::gameCard, this::manage, this::refresh);   // PEANUTS: the library is Home's game list (the cover grid, the Building filter with the build card and the progress card)""",
    """        engineGameBox.removeAllViews();
        dev.peanuts.ui.Library.fill(this, engineGameBox, games, Ondevice.cardView(), Ondevice::shows, this::gameCard, this::manage, this::refresh);
        dev.peanuts.ui.Library.showTPOYGames(this, gameBox);""")

insert_once(library,
    "    private static final String TPOY_PREFS =",
    """    private static LinearLayout tpoyGamesHost;

    /** TPOY-FEx: keep the engine game model for Build and Jugar, but do not render game cards on Home. */
    public static void showTPOYGames(Activity activity, LinearLayout host) {
        tpoyGamesHost = host;
        host.removeAllViews();
        host.setVisibility(View.GONE);
    }

    private static void renderTPOYGames() {
        LinearLayout host = tpoyGamesHost;
        if (host == null) return;
        if (Looper.myLooper() != Looper.getMainLooper()) {
            UI.post(Library::renderTPOYGames);
            return;
        }
        host.removeAllViews();
        host.setVisibility(View.GONE);
    }

""")
replace_once(library,
    "                    icons.put(id, b);\n                    BottomScreen.icon(id, b);",
    "                    icons.put(id, b);\n                    BottomScreen.icon(id, b);\n                    renderTPOYGames();")
replace_once(library,
    "UI.post(() -> { icons.put(x.titleId, b); BottomScreen.icon(x.titleId, b); TextView tile = tiles.get(x.titleId);",
    "UI.post(() -> { icons.put(x.titleId, b); BottomScreen.icon(x.titleId, b); renderTPOYGames(); TextView tile = tiles.get(x.titleId);")


# TPOY-FEx app identity: cheerful bubble mascot and display name.
manifest = "android/app/src/main/AndroidManifest.xml"
# TPOY-FEx: a floating alias only for the in-game Shader entry; home Driver remains full-screen.
dialog_style = ROOT / "android/app/src/main/res/values/tpoy_driver_dialog.xml"
dialog_style.write_text("""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="TPOYDriverDialog" parent="@android:style/Theme.DeviceDefault.Dialog.Alert">
        <item name="android:colorAccent">#FFFFD54F</item>
        <item name="android:windowBackground">#FF000000</item>
        <item name="android:backgroundDimAmount">0.72</item>
        <item name="android:windowCloseOnTouchOutside">true</item>
        <item name="android:windowMinWidthMajor">88%</item>
        <item name="android:windowMinWidthMinor">88%</item>
    </style>
</resources>
""", encoding="utf-8")
replace_once(manifest,
    '        <activity android:name="dev.peanuts.ui.DriverActivity" android:label="GPU driver" android:exported="false" android:theme="@style/Theme.Banana" />',
    '        <activity android:name="dev.peanuts.ui.DriverActivity" android:label="GPU driver" android:exported="false" android:theme="@style/Theme.Banana" />\n        <activity-alias android:name="${applicationId}.DriverDialog" android:targetActivity="dev.peanuts.ui.DriverActivity" android:exported="false" android:theme="@style/TPOYDriverDialog" />')
replace_once(manifest, 'android:icon="@mipmap/ic_launcher"', 'android:icon="@mipmap/ic_launcher"')
replace_once(manifest, 'android:roundIcon="@mipmap/ic_launcher_round"', 'android:roundIcon="@mipmap/ic_launcher"')
# Create the bubble mascot as a native vector asset (no external runtime dependency).
bubble = ROOT / "android/app/src/main/res/drawable/tpoy_bubble.xml"
bubble.write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#FFEAFBFF" android:strokeColor="#FF5634D2" android:strokeWidth="4"
        android:pathData="M54,7 C28,7 8,27 8,53 C8,79 28,100 54,100 C80,100 100,79 100,53 C100,27 80,7 54,7 Z"/>
    <path android:fillColor="#FFFFFFFF" android:pathData="M23,25 C29,14 42,12 48,17 C39,19 31,25 27,34 Z"/>
    <path android:fillColor="#FFFF8DB8" android:pathData="M17,60 C17,54 23,51 29,53 C36,55 36,63 30,66 C23,69 17,66 17,60 Z"/>
    <path android:fillColor="#FFFF8DB8" android:pathData="M79,60 C79,54 85,51 91,53 C98,55 98,63 92,66 C85,69 79,66 79,60 Z"/>
    <path android:fillColor="#FF17121F" android:pathData="M30,43 C30,35 36,30 42,32 C47,34 48,40 47,44 C44,39 40,37 36,39 C33,40 32,42 30,46 Z"/>
    <path android:fillColor="#FF17121F" android:pathData="M61,43 C61,35 67,30 73,32 C78,34 79,40 78,44 C75,39 71,37 67,39 C64,40 63,42 61,46 Z"/>
    <path android:fillColor="#FF17121F" android:pathData="M36,55 C36,48 43,46 54,46 C65,46 72,50 72,57 C72,68 64,78 54,78 C44,78 36,67 36,55 Z"/>
    <path android:fillColor="#FFFF5A9B" android:pathData="M42,64 C49,67 59,67 66,63 C64,73 59,77 54,77 C48,77 44,72 42,64 Z"/>
</vector>
""", encoding="utf-8")

foreground = "android/app/src/main/res/drawable/ic_launcher_foreground.xml"
replace_once(foreground,
    '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n    <item android:drawable="@drawable/ic_banana_happy" />\n    <item android:drawable="@drawable/ic_launcher_badge" />\n</layer-list>',
    '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n    <item android:drawable="@drawable/tpoy_bubble" />\n</layer-list>')
colors = "android/app/src/main/res/values/colors.xml"
replace_once(colors, '<color name="ic_launcher_background">#FF1E5B3A</color>',
             '<color name="ic_launcher_background">#FF5422C8</color>')


# TPOY-FEx: remove the first-run in-game menu layout question.
const_layout = "android/app/src/main/java/dev/peanuts/ui/LayoutChoice.java"
replace_once(const_layout,
    "        if (asked || setupRun || a.isFinishing() || PeanutsPrefs.menuLayoutPicked(a) || PeanutsPrefs.menuLayoutAsked(a) >= TIMES) return;",
    "        // TPOY-FEx: no layout-choice popup; store the default and continue silently.\n        if (!PeanutsPrefs.menuLayoutPicked(a)) PeanutsPrefs.menuLayoutPick(a, PeanutsPrefs.LAYOUT_TWO);\n        if (asked || setupRun || a.isFinishing() || PeanutsPrefs.menuLayoutPicked(a) || PeanutsPrefs.menuLayoutAsked(a) >= TIMES) return;")

# TPOY-FEx: compact Key picker, black background and yellow text.
replace_once(lib_settings,
    """    public static void pickKeys(Activity a) {
        Sheet.Body box = new Sheet.Body(a);
        box.text(KEYS_FIRMWARE_GUIDANCE);
        PUi.sheet(a, "Firmware and keys", box)
                .setPositiveButton("Choose keys", (d, w) -> pickFile(a, REQ_KEYS, "Pick your prod.keys"))
                .setNegativeButton("Cancel", null).show();
    }""",
    """    public static void pickKeys(Activity a) {
        Sheet.Body box = new Sheet.Body(a);
        AlertDialog dialog = PUi.sheet(a, "Key", box)
                .setPositiveButton("Elegir Key", (d, w) -> pickFile(a, REQ_KEYS, "Selecciona tu prod.keys"))
                .setNegativeButton("Cancelar", null).show();
        styleTpoyKeyDialog(a, dialog);
    }

    private static void styleTpoyKeyDialog(Activity a, AlertDialog dialog) {
        if (dialog == null) return;
        android.view.Window window = dialog.getWindow();
        if (window != null) window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.BLACK));
        android.view.View decor = window == null ? null : window.getDecorView();
        styleTpoyKeyView(decor);
        for (int which : new int[] {AlertDialog.BUTTON_POSITIVE, AlertDialog.BUTTON_NEGATIVE, AlertDialog.BUTTON_NEUTRAL}) {
            android.widget.Button button = dialog.getButton(which);
            if (button != null) button.setTextColor(0xFFFFD54F);
        }
    }

    private static void styleTpoyKeyView(android.view.View view) {
        if (view == null) return;
        view.setBackgroundColor(android.graphics.Color.BLACK);
        if (view instanceof android.widget.TextView) ((android.widget.TextView) view).setTextColor(0xFFFFD54F);
        if (view instanceof android.view.ViewGroup) {
            android.view.ViewGroup group = (android.view.ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) styleTpoyKeyView(group.getChildAt(i));
        }
    }""")

# TPOY-FEx: shader preparation screen shows only a yellow progress line and percentage.
prepare_cover = "android/app/src/main/java/dev/peanuts/ui/PrepareCover.java"
replace_once(prepare_cover,
    """    private final Peanut peanut;
    private final ProgressBar bar;
    private final TextView count;
    private final BananaBackgroundView back;""",
    """    private final ProgressBar bar;
    private final TextView count;""")
replace_once(prepare_cover,
    """        setClickable(true);   // nothing under it takes a touch
        setBackgroundColor(PUi.col(a, R.color.bn_bg));
        back = new BananaBackgroundView(a);
        addView(back, new LayoutParams(-1, -1));
        back.setRunning(true);

        LinearLayout col = new LinearLayout(a);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setGravity(Gravity.CENTER_HORIZONTAL);
        int pad = PUi.dp(a, 24);
        col.setPadding(pad, pad, pad, pad);

        // The cover, the peanut over its lower right corner (alone and larger when the game has no cover yet)
        Bitmap icon = cover(a, titleId);
        int side = PUi.dp(a, 176), nut = PUi.dp(a, icon != null ? 104 : 140), out = PUi.dp(a, 44);
        FrameLayout art = new FrameLayout(a);
        if (icon != null) {
            ImageView img = new ImageView(a);
            img.setImageBitmap(icon);
            img.setScaleType(ImageView.ScaleType.CENTER_CROP);
            final float r = PUi.dp(a, 18);
            img.setOutlineProvider(new ViewOutlineProvider() { @Override public void getOutline(View v, Outline o) { o.setRoundRect(0, 0, v.getWidth(), v.getHeight(), r); } });
            img.setClipToOutline(true);
            img.setElevation(PUi.dp(a, 6));
            LayoutParams ip = new LayoutParams(side, side);
            ip.rightMargin = out; ip.bottomMargin = out * 2 / 3;
            art.addView(img, ip);
        }
        peanut = new Peanut(a);
        // on a round card of its own, so it reads on any cover
        peanut.setBackground(PUi.round(PUi.col(a, R.color.bn_card), nut / 2f, PUi.col(a, R.color.bn_banana_deep), PUi.dp(a, 3)));
        peanut.setElevation(PUi.dp(a, 10));
        art.addView(peanut, new LayoutParams(nut, nut, icon != null ? Gravity.BOTTOM | Gravity.END : Gravity.CENTER));
        col.addView(art, new LinearLayout.LayoutParams(-2, -2));

        if (name != null && !name.isEmpty() && !"null".equals(name)) {
            TextView title = PUi.text(a, name, 22, R.color.bn_text, 700);
            title.setGravity(Gravity.CENTER);
            title.setMaxLines(2);
            LinearLayout.LayoutParams tp = new LinearLayout.LayoutParams(PUi.dp(a, 420), -2);
            tp.topMargin = PUi.dp(a, 18);
            col.addView(title, tp);
        }
        bar = Strip.of(a, PUi.col(a, R.color.bn_card_stroke), false);
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(PUi.dp(a, 340), -2);
        bp.topMargin = PUi.dp(a, 16);
        col.addView(bar, bp);
        count = PUi.text(a, "Preparing shaders", 15, R.color.bn_text, 500);
        count.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-2, -2);
        cp.topMargin = PUi.dp(a, 10);
        col.addView(count, cp);
        TextView drv = PUi.text(a, driver == null ? "For the system's graphics driver" : "For the graphics driver " + driver, 14, R.color.bn_text_2, 500);
        drv.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams dp = new LinearLayout.LayoutParams(-2, -2);
        dp.topMargin = PUi.dp(a, 6);
        col.addView(drv, dp);
        TextView once = PUi.small(a, "This happens once for each graphics driver. After that the game starts right away.");
        once.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams op = new LinearLayout.LayoutParams(-2, -2);
        op.topMargin = PUi.dp(a, 14);
        col.addView(once, op);

        addView(col, new LayoutParams(-2, -2, Gravity.CENTER));

        // Top right, as Home's header: Play anyway (what is prepared so far is kept, the rest at the next start) and Close
        LinearLayout actions = new LinearLayout(a);
        actions.setOrientation(LinearLayout.HORIZONTAL);
        final View[] play = new View[1];
        play[0] = Library.headerAction(a, R.drawable.ic_play, "Play anyway", "Play anyway: start the game now and prepare the rest next time", null, v -> {
            if (skipped) return;
            skipped = true;
            play[0].setAlpha(0.4f);
            count.setText("Finishing the shader in progress, then the game starts");   // (a large one can take most of a minute)
            playAnyway.run();
        });
        actions.addView(play[0], PUi.wrap());
        View shut = Library.headerAction(a, R.drawable.ic_close, "Close", "Close: leave the game. Shaders prepared up to the last half minute are kept", null, v -> { if (closed) return; closed = true; close.run(); });
        LinearLayout.LayoutParams sp = PUi.wrap();
        sp.leftMargin = PUi.dp(a, 14);
        actions.addView(shut, sp);
        LayoutParams ap = new LayoutParams(-2, -2, Gravity.TOP | Gravity.END);
        ap.topMargin = PUi.dp(a, 16); ap.rightMargin = PUi.dp(a, 20);
        addView(actions, ap);""",
    """        setClickable(true);
        setBackgroundColor(android.graphics.Color.BLACK);

        // TPOY-FEx: show the user's Smash Ultimate arena image behind shader progress.
        // CENTER_CROP fills the complete screen without leaving empty bands.
        android.widget.ImageView loadingImage = new android.widget.ImageView(a);
        loadingImage.setImageResource(R.drawable.tpoy_shader_loading_background);
        loadingImage.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
        loadingImage.setContentDescription("Super Smash Bros. Ultimate shader loading background");
        addView(loadingImage, new LayoutParams(-1, -1));

        LinearLayout col = new LinearLayout(a);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setGravity(Gravity.START);
        int pad = PUi.dp(a, 8);
        col.setPadding(pad, pad, pad, pad);

        bar = new ProgressBar(a, null, android.R.attr.progressBarStyleHorizontal);
        bar.setIndeterminate(false);
        bar.setMax(1000);
        bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xFFFFD54F));
        bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xFF454545));
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(PUi.dp(a, 116), PUi.dp(a, 4));
        col.addView(bar, bp);

        count = new TextView(a);
        count.setText("0%");
        count.setTextColor(0xFFFFD54F);
        count.setTextSize(18);
        count.setGravity(Gravity.START);
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-2, -2);
        cp.topMargin = PUi.dp(a, 3);
        col.addView(count, cp);

        LayoutParams progressPosition = new LayoutParams(-2, -2, Gravity.TOP | Gravity.START);
        progressPosition.leftMargin = PUi.dp(a, 12);
        progressPosition.topMargin = PUi.dp(a, 12);
        addView(col, progressPosition);""")
replace_once(prepare_cover,
    """        bar.setMax(total);
        bar.setProgress(done);
        count.setText(PUi.joined("Preparing shaders", String.format(Locale.US, "%,d of %,d", done, total), (int) (100L * done / total) + "%"));
        peanut.open(done / (float) total);""",
    """        bar.setMax(total);
        bar.setProgress(done);
        count.setText((int) (100L * done / total) + "%");""")
replace_once(prepare_cover,
    "    @Override protected void onDetachedFromWindow() { back.setRunning(false); super.onDetachedFromWindow(); }",
    "    @Override protected void onDetachedFromWindow() { super.onDetachedFromWindow(); }")


# TPOY-FEx: diagnose .nup import checks and surface failures instead of silently losing the background thread.
replace_once(main, "    private void addAll(List<File> picked, boolean single) {\n        dev.peanuts.ui.Toasts.makeText(this, single ? \"Checking \" + picked.get(0).getName() + \"…\" : \"Checking \" + picked.size() + \" games…\", Toast.LENGTH_SHORT).show();\n        new Thread(() -> {\n            List<Pick> out = new ArrayList<>();\n            for (File g : picked) {\n                Pick k = new Pick(g);\n                out.add(k);\n                if (Nup.wrongCase(g)) { k.error = g.getName() + \": rename it so that its name ends in \\\".nup\\\" or \\\".nsp\\\" (lower case).\"; continue; }\n                try { k.id = Pack.playableIdOf(g); } catch (IOException e) {   // playableIdOf: program 0, else a program n > 0 this APK runs (a Switch 2 Edition)\n                    k.error = e.getMessage();\n                    if (e instanceof Nsp.Refused) k.plain = ((Nsp.Refused) e).plain;\n                    android.util.Log.w(\"nxnative\", \"[RED] Add game: \" + g.getName() + \": \" + e);\n                    continue;\n                }\n                List<String> members = Pack.nupMembers(g);   // a collection's .nup: a card per game in it, each with its own pack\n                fill(k, single && members.size() < 2);\n                for (int m = 1; m < members.size(); m++) {\n                    Pick o = new Pick(g);\n                    o.id = members.get(m);\n                    out.add(o);\n                    fill(o, false);\n                }\n            }\n            boolean one = single && out.size() == 1;   // a collection picked alone sums up its games as several do\n            runOnUiThread(() -> { if (!isFinishing()) added(out, one); });\n        }, \"nx-add-game\").start();\n    }", "    private void addAll(List<File> picked, boolean single) {\n        dev.peanuts.ui.Toasts.makeText(this, single ? \"Checking \" + picked.get(0).getName() + \"…\" : \"Checking \" + picked.size() + \" games…\", Toast.LENGTH_SHORT).show();\n        android.util.Log.i(\"nxnative\", \"[TPOY][NUP] addAll start: single=\" + single + \", count=\" + picked.size() + \", files=\" + picked);\n        new Thread(() -> {\n            long startedAt = android.os.SystemClock.elapsedRealtime();\n            try {\n            List<Pick> out = new ArrayList<>();\n            for (File g : picked) {\n                android.util.Log.i(\"nxnative\", \"[TPOY][NUP] checking file: \" + g + \", exists=\" + g.exists() + \", readable=\" + g.canRead() + \", bytes=\" + g.length());\n                Pick k = new Pick(g);\n                out.add(k);\n                if (Nup.wrongCase(g)) { k.error = g.getName() + \": rename it so that its name ends in \\\".nup\\\" or \\\".nsp\\\" (lower case).\"; continue; }\n                try { k.id = Pack.playableIdOf(g); } catch (IOException e) {   // playableIdOf: program 0, else a program n > 0 this APK runs (a Switch 2 Edition)\n                    k.error = e.getMessage();\n                    if (e instanceof Nsp.Refused) k.plain = ((Nsp.Refused) e).plain;\n                    android.util.Log.w(\"nxnative\", \"[RED] Add game: \" + g.getName() + \": \" + e);\n                    continue;\n                }\n                android.util.Log.i(\"nxnative\", \"[TPOY][NUP] resolving NUP members: \" + g.getName());\n                List<String> members = Pack.nupMembers(g);\n                android.util.Log.i(\"nxnative\", \"[TPOY][NUP] members resolved: \" + members.size());   // a collection's .nup: a card per game in it, each with its own pack\n                fill(k, single && members.size() < 2);\n                for (int m = 1; m < members.size(); m++) {\n                    Pick o = new Pick(g);\n                    o.id = members.get(m);\n                    out.add(o);\n                    fill(o, false);\n                }\n            }\n            boolean one = single && out.size() == 1;   // a collection picked alone sums up its games as several do\n            android.util.Log.i(\"nxnative\", \"[TPOY][NUP] checks finished in \" + (android.os.SystemClock.elapsedRealtime() - startedAt) + \" ms; picks=\" + out.size());\n            runOnUiThread(() -> { if (!isFinishing()) added(out, one); });\n            } catch (Throwable failure) {\n                android.util.Log.e(\"nxnative\", \"[TPOY][NUP] FATAL while checking selected game(s): \" + picked, failure);\n                runOnUiThread(() -> {\n                    if (!isFinishing()) error(\"No se pudo comprobar el archivo del juego: \" + failure.getClass().getSimpleName() + \": \" + String.valueOf(failure.getMessage()) + \". Revisa el registro TPOY para ver el detalle.\");\n                });\n            }\n        }, \"nx-add-game\").start();\n    }")

# TPOY-FEx: a single selected .nup may expand into multiple title IDs. The upstream
# multi-item branch only creates Prepare cards in the hidden engine library; route the
# first validated member through the original Ondevice confirmation so the user sees
# Cancelar / Preparar before any on-device build starts.
insert_once(main,
    "        List<String> ok = new ArrayList<>(), unsupported = new ArrayList<>(), prepare = new ArrayList<>(), noPack = new ArrayList<>(), failed = new ArrayList<>(), twice = new ArrayList<>();",
    """        if (!picks.isEmpty() && Nup.isNup(picks.get(0).game)) {
            File selectedNup = picks.get(0).game;
            boolean oneSelectedFile = true;
            for (Pick item : picks) if (!selectedNup.equals(item.game)) { oneSelectedFile = false; break; }
            if (oneSelectedFile) {
                for (Pick item : picks) {
                    if (item.error != null || item.unsupported) continue;
                    if (item.pack != null) {
                        addWithPack(item.game, item.id, item.pack.dir, null);
                        return;
                    }
                    if (item.dump || (item.found != null && item.found.error == null) || (item.found != null && item.found.otherBuild)) {
                        android.util.Log.i("nxnative", "[TPOY][NUP] showing original Prepare confirmation for selected collection, titleId=" + item.id);
                        Ondevice.prepare(this, item.game, false);
                        return;
                    }
                }
            }
        }
""")


# TPOY-FEx: simplify gameplay notices and keep a compact FPS + battery-temperature HUD.
exit_watch = "android/app/src/main/java/dev/nxnative/android/ExitWatch.java"
replace_once(exit_watch,
    "                showing = b.show();",
    """                // TPOY-FEx: retain exit diagnostics without showing the interruption dialog.
                shown(a);""")

replace_once(main,
    """        // PEANUTS begin: recommend Turnip before a system-driver launch, or warn before a known bad driver build's, each with a one-launch bypass.
        if (GpuDriver.launchesSystem(this, g.titleId) && Readiness.customDriversFit(Prefs.facts(this, Recommend.SYSTEM))) {   // only where a custom driver can load: a Mali, Xclipse or PowerVR GPU has its system driver alone
            new dev.peanuts.ui.Sheet(this).setTitle("Turnip recommended")
                    .setMessage("You're about to play with the system GPU driver. We recommend Turnip for better game compatibility and stability."
                            + (GpuDriver.selected(this, g.titleId) != null ? "\\n\\nAn extra driver setting is forcing the system driver. Change that setting to use your selected driver." : ""))
                    .setPositiveButton("Choose driver", (d, w) -> {
                        gameSettings(g);
                        dev.peanuts.ui.DriverActivity.openForGame(this, g.titleId, g.name);
                    })
                    .setNeutralButton("Play anyway", (d, w) -> startWithDriver(g))
                    .setNegativeButton("Cancel", null).show();
            return;
        }
        // A known bad build (KnownDrivers) on this GPU: asked at each start, the player decides""",
    """        // TPOY-FEx: bypass the Turnip recommendation; use the current driver selection.
        // A known bad build (KnownDrivers) on this GPU: asked at each start, the player decides""")

hud = "android/app/src/main/java/dev/peanuts/overlay/Hud.java"
replace_once(hud,
    'static String style(SharedPreferences p) { return p.getString(STYLE, "table"); }',
    'static String style(SharedPreferences p) { return p.getString(STYLE, "pill"); }')
replace_once(hud,
    'static String preset(SharedPreferences p) { return p.getString(PRESET, "pill".equals(style(p)) ? "normal" : HudSettings.DEFAULT_PRESET); }',
    'static String preset(SharedPreferences p) { return p.getString(PRESET, "minimal"); }')

hud_settings = "android/app/src/main/java/dev/peanuts/overlay/HudSettings.java"
replace_once(hud_settings,
    'static final String[] PILL_MINIMAL = {"fps"};',
    'static final String[] PILL_MINIMAL = {"fps", "battery"};')


# TPOY-FEx: replace the branded game-start cover with a plain black screen.
start_cover = "android/app/src/main/java/dev/peanuts/ui/StartCover.java"
replace_once(start_cover,
    "        g.setBackgroundColor(PUi.col(act, R.color.bn_bg));",
    "        g.setBackgroundColor(android.graphics.Color.BLACK);")
replace_once(start_cover,
    "        back = new BananaBackgroundView(act);\n        BackgroundFlow.clock(back);",
    "        back = new BananaBackgroundView(act);\n        back.setVisibility(View.GONE);   // TPOY-FEx: no decorative background during game startup.\n        BackgroundFlow.clock(back);")
replace_once(start_cover,
    "        addView(col, new LayoutParams(-2, -2, Gravity.CENTER));",
    "        col.setVisibility(View.GONE);   // TPOY-FEx: hide game art, peanut mark and title; keep a full black cover.\n        addView(col, new LayoutParams(-2, -2, Gravity.CENTER));")


# TPOY-FEx: concise game-source labels and a fixed green FPS indicator.
replace_once(main,
    'new String[] {"A folder (with base/, and updates/ if any)", "A .nup file, or an NSP Box .nsp file"}',
    'new String[] {"Carpeta", ".nup"}')

hud = "android/app/src/main/java/dev/peanuts/overlay/Hud.java"
replace_once(hud,
    """            int col = lv == 2 ? RED : lv == 1 ? dev.peanuts.ingame.Look.BAD : dev.peanuts.ingame.Look.YELLOW;""",
    """            int col = 0xFF00C853;   // TPOY-FEx: always green FPS indicator.""")
replace_once(hud,
    """            Row r = row(0, "FPS", !fresh ? "--" : rate[3] == 1 || rate[3] == 2 ? fmt("%.0f→%.0f", rate[0], rate[1]) : fmt("%.0f", rate[0]), -1, pace);
            r.big = true;""",
    """            Row r = row(0, "FPS", !fresh ? "--" : rate[3] == 1 || rate[3] == 2 ? fmt("%.0f→%.0f", rate[0], rate[1]) : fmt("%.0f", rate[0]), -1, pace);
            r.color = 0xFF00C853;   // TPOY-FEx: always green FPS text.
            r.big = true;""")


# TPOY-FEx: Yuzu-inspired visual skin for the existing Peanuts touch controls.
# Keep the exact control IDs, touch hitboxes, positions and host input mapping unchanged.
controls_painter = "android/app/src/main/java/dev/nxnative/android/ControlsPainter.java"
replace_once(controls_painter,
    "edge.setStrokeWidth(dp);",
    "edge.setStrokeWidth(1.45f * dp);")
replace_once(controls_painter,
    "edge.setColor(argb(0.22f * clear(), 0xFFFFFF));",
    "edge.setColor(argb(0.68f * clear(), 0xFFFFFF));")
replace_once(controls_painter,
    "fill.setShadowLayer(2.5f * dp, 0, 1.5f * dp, argb(0.42f * Math.min(1, opacity / 0.7f), 0));",
    "fill.setShadowLayer(1.0f * dp, 0, 0.6f * dp, argb(0.24f * Math.min(1, opacity / 0.7f), 0));")


# TPOY-FEx: translate the native layout editor; its drag, pinch and per-control +/- sizing stay intact.
touch_controls = "android/app/src/main/java/dev/nxnative/android/TouchControls.java"
replace_line_containing(touch_controls,
    'private static final String[] TOOL =',
    '    private static final String[] TOOL = {"Este juego", "Deshacer", "Cuadrícula", "Botones", "Colores", "Arriba", "Centro", "Abajo", "Restablecer", "Listo"};')
replace_line_containing(touch_controls,
    'private static final String[] BAR =',
    '    private static final String[] BAR = {"−", "+", "Ocultar", "Restablecer", "Cancelar", "Aceptar", "Modo", "Aspecto"};')

game_activity = "android/app/src/main/java/dev/nxnative/android/GameActivity.java"
insert_once(game_activity, "import android.content.Context;", "import android.content.Intent;\n")

insert_once(game_activity,
    "    @Override protected void onResume() {",
    """    private void styleTPOYDialogView(android.view.View view) {
        if (view instanceof android.widget.TextView) {
            ((android.widget.TextView) view).setTextColor(0xFFFFD54F);
        }
        if (view instanceof android.view.ViewGroup) {
            android.view.ViewGroup group = (android.view.ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                styleTPOYDialogView(group.getChildAt(i));
            }
        }
    }

""");
insert_once(game_activity,
    "    @Override protected void onResume() {",
    """    @Override protected void onActivityResult(int request, int result, android.content.Intent data) {
        super.onActivityResult(request, result, data);
        if (request == dev.peanuts.ui.DriverActivity.REQUEST_GAME && result == RESULT_OK) {
            getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS).edit().putBoolean("tpoy_restart_after_shader", true).commit();
            end();
            return;
        }
        if (request != 7418 && request != 7419) return;
        if (result != RESULT_OK || data == null || data.getData() == null) return;
        android.net.Uri picked = data.getData();
        try {
            getContentResolver().takePersistableUriPermission(picked,
                    data.getFlags() & (android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION | android.content.Intent.FLAG_GRANT_WRITE_URI_PERMISSION));
        } catch (SecurityException ignored) {}
        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS).edit()
                .putString("tpoy_import_save_uri", picked.toString())
                .putBoolean("tpoy_import_save_tree", request == 7419)
                .putString("tpoy_import_save_title", titleId())
                .putString("tpoy_import_save_name", getIntent().getStringExtra("name"))
                .putString("tpoy_import_save_game", getIntent().getStringExtra("game"))
                .putString("tpoy_import_save_pack", getIntent().getStringExtra("pack"))
                .commit();
        end();
    }

""")

# TPOY-FEx: simplify the pause screen to its single Spanish label.
replace_once(game_activity,
    '        pausedView.setText("Paused\\n\\nTap to continue  (A or Start on a gamepad)");',
    '        pausedView.setText("Pausado");')

# TPOY-FEx: stronger charcoal translucent controls, clear white outlines and white labels.
replace_once(controls_painter,
    '    private float fillA(int rgb) { return Math.min(1, (rgb == Colors.NONE ? 0.8f : 1.25f) * opacity); }',
    '    private float fillA(int rgb) { return Math.min(0.78f, (rgb == Colors.NONE ? 0.72f : 1.10f) * opacity); }')
# The following base() customization below handles the complete fill expression.
# inkFor() is already forced to white in the earlier controls skin patch.

# TPOY-FEx: replace the complete notification builder method; do not splice individual chained calls.
pack_service = "android/app/src/ondevice/java/dev/nxnative/android/PackService.java"
p = ROOT / pack_service
source = p.read_text(encoding="utf-8")
method_start = source.index("    private Notification note(Job j) {")
method_end = source.index("\n    }\n}", method_start) + len("\n    }")
method = """    private Notification note(Job j) {
        Intent open = new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        Notification.Builder b = new Notification.Builder(this, CHANNEL)
                .setSmallIcon(R.drawable.ic_banana_mono)
                .setOnlyAlertOnce(true)
                .setCategory(Notification.CATEGORY_PROGRESS)
                .setForegroundServiceBehavior(Notification.FOREGROUND_SERVICE_IMMEDIATE)
                .setContentIntent(PendingIntent.getActivity(this, 0, open, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT))
                .setContentTitle("");
        if (j == null) {
            return b.setContentText("").setProgress(100, 0, true).setOngoing(true).build();
        }
        int pct = (int) Math.max(0, Math.min(100, Math.round(j.overall() * 100)));
        String state = j.state();
        boolean running = state.equals("running") && worker != null;
        boolean finished = state.equals("done");
        if (finished) {
            return b.setContentText("").setProgress(100, 100, false).setAutoCancel(true).build();
        }
        return b.setContentText(pct + " %")
                .setProgress(100, pct, false)
                .setOngoing(running || worker != null)
                .build();
    }"""
p.write_text(source[:method_start] + method + source[method_end:], encoding="utf-8")

# TPOY-FEx: black-and-yellow styling for the Game source picker only.
insert_once(main,
    "    /** Add game: the dump is a folder (base/, updates/) or one .nup file (NUP.md); the user says which, then the system picker opens for it */",
    """    private void tintTpoySheetText(android.view.View view, int color) {
        if (view instanceof android.widget.TextView) ((android.widget.TextView) view).setTextColor(color);
        if (view instanceof android.view.ViewGroup) {
            android.view.ViewGroup group = (android.view.ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) tintTpoySheetText(group.getChildAt(i), color);
        }
    }

    private void showTpoyGameSourceSheet(dev.peanuts.ui.Sheet sheet) {
        android.app.AlertDialog dialog = sheet.show();
        android.view.Window window = dialog.getWindow();
        if (window != null) window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.BLACK));
        int yellow = 0xFFFFD54F;
        tintTpoySheetText(dialog.getWindow().getDecorView(), yellow);
        android.widget.ListView choices = dialog.getListView();
        if (choices != null) {
            choices.setBackgroundColor(android.graphics.Color.BLACK);
            choices.setDivider(new android.graphics.drawable.ColorDrawable(0xFF292929));
            choices.setDividerHeight(1);
            choices.post(() -> tintTpoySheetText(choices, yellow));
        }
        for (int which : new int[] {android.app.AlertDialog.BUTTON_POSITIVE, android.app.AlertDialog.BUTTON_NEGATIVE, android.app.AlertDialog.BUTTON_NEUTRAL}) {
            android.widget.Button button = dialog.getButton(which);
            if (button != null) button.setTextColor(yellow);
        }
    }

    /** Add game: the dump is a folder (base/, updates/) or one .nup file (NUP.md); the user says which, then the system picker opens for it */""")
replace_once(main,
    """        new dev.peanuts.ui.Sheet(this).setTitle("Add game: your dump is…")
                .setItems(new String[] {"Carpeta", ".nup"}, (d, w) -> {
                    if (w == 0) pickFolder(PICK_GAME, "Pick your dump folder (with base/, and updates/ if any)");
                    else pickNup();
                })
                .setNegativeButton("Cancel", null).show();""",
    """        showTpoyGameSourceSheet(new dev.peanuts.ui.Sheet(this).setTitle("Seleccionar Game")
                .setItems(new String[] {".nup"}, (d, w) -> pickNup())
                .setNegativeButton("Cancelar", null));""")


# TPOY-FEx: the menu switch controls the real Peanuts overlay path, including the native host.
game_activity = "android/app/src/main/java/dev/nxnative/android/GameActivity.java"
replace_once(game_activity,
    '    private boolean overlayOn() { return overlayEnv != null ? overlayEnv : Prefs.overlay(this); }',
    '    private boolean overlayOn() { return (overlayEnv != null ? overlayEnv : Prefs.overlay(this)) && getSharedPreferences("launcher", MODE_PRIVATE).getBoolean("tpoy_runtime_fps", true); }')

# TPOY-FEx: in-game T menu. Keep the existing game controls and engine pipeline intact.
insert_once(game_activity,
    "        root.addView(panel, new FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));",
    """        // TPOY-FEx: movable in-game quick menu.
        TextView tpoyMenu = new TextView(this);
        tpoyMenu.setText("T");
        tpoyMenu.setTextColor(Color.WHITE);
        tpoyMenu.setTextSize(18);
        tpoyMenu.setTypeface(Typeface.DEFAULT_BOLD);
        tpoyMenu.setGravity(Gravity.CENTER);
        tpoyMenu.setClickable(true);
        android.graphics.drawable.GradientDrawable tpoyMenuBg = new android.graphics.drawable.GradientDrawable();
        tpoyMenuBg.setColor(0xDD101010);
        tpoyMenuBg.setCornerRadius(12 * getResources().getDisplayMetrics().density);
        tpoyMenuBg.setStroke(Math.max(1, Math.round(getResources().getDisplayMetrics().density)), 0xFF00C853);
        tpoyMenu.setBackground(tpoyMenuBg);
        float tpoyDp = getResources().getDisplayMetrics().density;
        FrameLayout.LayoutParams tp = new FrameLayout.LayoutParams(Math.round(42 * tpoyDp), Math.round(42 * tpoyDp), Gravity.TOP | Gravity.LEFT);
        root.addView(tpoyMenu, tp);
        controls.onEditStart = () -> { panel.close(); InGamePanel.closeOne(); pausedView.setVisibility(View.GONE); tpoyMenu.setVisibility(View.GONE); };
        controls.onEditEnd = () -> { tpoyMenu.setVisibility(View.VISIBLE); if (paused) pausedView.setVisibility(View.VISIBLE); };
        android.content.SharedPreferences tpoyPrefs = getSharedPreferences("launcher", MODE_PRIVATE);
        tpoyMenu.post(() -> {
            float savedX = tpoyPrefs.getFloat("tpoy_menu_x", -1f);
            float savedY = tpoyPrefs.getFloat("tpoy_menu_y", -1f);
            tpoyMenu.setX(savedX >= 0 ? Math.min(savedX, Math.max(0, root.getWidth() - tpoyMenu.getWidth())) : Math.max(0, root.getWidth() - tpoyMenu.getWidth() - 12 * tpoyDp));
            tpoyMenu.setY(savedY >= 0 ? Math.min(savedY, Math.max(0, root.getHeight() - tpoyMenu.getHeight())) : 28 * tpoyDp);
        });
        tpoyMenu.setOnClickListener(v -> {
            String[] choices = {"Modo de consola", "Pantalla", "Modificar controles",
                    "Overlay FPS: " + (tpoyPrefs.getBoolean("tpoy_runtime_fps", true) ? "Ocultar" : "Mostrar"),
                    "Transparencia de controles",
                    controls.getVisibility() == View.VISIBLE ? "Ocultar controles" : "Mostrar controles",
                    "Shader", "Resolución", "Import Save"};
            new AlertDialog.Builder(this).setTitle("TPOY-FEx")
                    .setItems(choices, (dialog, which) -> {
                        if (which == 0) {
                            if (ScreenMode.fixed(titleId()) != null) {
                                Toast.makeText(this, "Este juego fija el modo de consola desde su perfil.", Toast.LENGTH_LONG).show();
                                return;
                            }
                            String[] modes = {"Acoplado: hasta 1080p", "Portátil: hasta 720p, menor carga gráfica", "540p: menor carga gráfica"};
                            int currentMode = ScreenMode.mode(this, titleId());
                            int currentScale = ResScale.quarters(this, titleId());
                            int selectedMode = currentMode == 1 && currentScale == 3 ? 2 : currentMode;
                            new AlertDialog.Builder(this).setTitle("Modo de consola")
                                    .setSingleChoiceItems(modes, selectedMode, (d, selected) -> {
                                        // 540p = handheld 720p × native 0.75 render scale (960×540 at 16:9).
                                        ScreenMode.set(this, titleId(), selected == 0 ? 0 : 1);
                                        ResScale.set(this, titleId(), selected == 2 ? 3 : 4);
                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();
                                    }).setNegativeButton("Cancelar", null).show();
                        } else if (which == 1) {
                            String[] pictureModes = {"Ajustar", "Completo"};
                            new AlertDialog.Builder(this).setTitle("Pantalla")
                                    .setSingleChoiceItems(pictureModes, runStretch() ? 1 : 0, (d, selected) -> {
                                        picture(selected == 1, runPictureSize());
                                        d.dismiss();
                                    }).setNegativeButton("Cancelar", null).show();
                        } else if (which == 2) {
                            controls.startEditLayout();
                        } else if (which == 3) {
                            boolean show = !tpoyPrefs.getBoolean("tpoy_runtime_fps", true);
                            tpoyPrefs.edit().putBoolean("tpoy_runtime_fps", show).apply();
                        } else if (which == 4) {
                            android.widget.SeekBar opacity = new android.widget.SeekBar(this);
                            opacity.setMax(90);
                            opacity.setProgress(Math.max(0, Math.min(90, Math.round(tpoyPrefs.getFloat("tpoy_controls_opacity", 0.70f) * 100f) - 10)));
                            android.widget.TextView value = new android.widget.TextView(this);
                            value.setTextColor(0xFFFFD54F);
                            value.setTextSize(16);
                            value.setGravity(Gravity.CENTER);
                            value.setText((opacity.getProgress() + 10) + "%");
                            android.widget.LinearLayout box = new android.widget.LinearLayout(this);
                            box.setOrientation(android.widget.LinearLayout.VERTICAL);
                            int pad = Math.round(18 * tpoyDp);
                            box.setPadding(pad, pad, pad, pad);
                            box.addView(value);
                            box.addView(opacity);
                            final float originalOpacity = tpoyPrefs.getFloat("tpoy_controls_opacity", 0.70f);
                            opacity.setOnSeekBarChangeListener(new android.widget.SeekBar.OnSeekBarChangeListener() {
                                @Override public void onProgressChanged(android.widget.SeekBar bar, int progress, boolean fromUser) {
                                    float amount = (progress + 10) / 100f;
                                    value.setText((progress + 10) + "%");
                                    controls.setTPOYOpacity(amount);
                                }
                                @Override public void onStartTrackingTouch(android.widget.SeekBar bar) {}
                                @Override public void onStopTrackingTouch(android.widget.SeekBar bar) {}
                            });
                            AlertDialog opacityDialog = new AlertDialog.Builder(this).setTitle("Transparencia")
                                    .setView(box)
                                    .setNegativeButton("Cancelar", (cancelDialog, buttonId) -> {
                                        controls.setTPOYOpacity(originalOpacity);
                                    })
                                    .setPositiveButton("Aplicar", (applyDialog, buttonId) -> {
                                        float amount = (opacity.getProgress() + 10) / 100f;
                                        tpoyPrefs.edit().putFloat("tpoy_controls_opacity", amount).apply();
                                        controls.setTPOYOpacity(amount);
                                    }).create();
                            opacityDialog.setOnShowListener(d -> {
                                android.view.Window window = opacityDialog.getWindow();
                                if (window != null) window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
                                android.widget.Button cancel = opacityDialog.getButton(AlertDialog.BUTTON_NEGATIVE);
                                android.widget.Button apply = opacityDialog.getButton(AlertDialog.BUTTON_POSITIVE);
                                if (cancel != null) cancel.setTextColor(0xFFFFD54F);
                                if (apply != null) apply.setTextColor(0xFFFFD54F);
                                styleTPOYDialogView(opacityDialog.getWindow().getDecorView());
                            });
                            opacityDialog.show();
                        } else if (which == 5) {
                            boolean show = controls.getVisibility() != View.VISIBLE;
                            controls.setVisibility(show ? View.VISIBLE : View.GONE);
                            tpoyPrefs.edit().putBoolean("tpoy_controls_visible", show).apply();
                        } else if (which == 6) {
                            dev.peanuts.ui.DriverActivity.openForGameDialog(this, titleId(), getIntent().getStringExtra("name"));
                        } else if (which == 7) {
                            String[] scales = {"1x", "0.75x"};
                            int selectedScale = dev.nxnative.android.ResScale.quarters(this, titleId()) == 3 ? 1 : 0;
                            new dev.peanuts.ui.Sheet(this).setTitle("Resolución")
                                    .setSingleChoiceItems(scales, selectedScale, (d, selected) -> {
                                        dev.nxnative.android.ResScale.set(this, titleId(), selected == 0 ? 4 : 3);
                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();
                                    }).setNegativeButton("Cancelar", null).show();
                        } else if (which == 8) {
                            Intent saveZip = new Intent(Intent.ACTION_OPEN_DOCUMENT)
                                    .addCategory(Intent.CATEGORY_OPENABLE)
                                    .setType("application/zip");
                            startActivityForResult(saveZip, 7418);
                        }
                    }).setNegativeButton("Cerrar", null).show();
        });
        final float[] drag = {-1f, -1f, 0f, 0f};
        final boolean[] moved = {false};
        final int touchSlop = android.view.ViewConfiguration.get(this).getScaledTouchSlop();
        tpoyMenu.setOnTouchListener((v, event) -> {
            int action = event.getActionMasked();
            if (action == android.view.MotionEvent.ACTION_DOWN) {
                drag[0] = event.getRawX(); drag[1] = event.getRawY();
                drag[2] = v.getX(); drag[3] = v.getY(); moved[0] = false;
                return true;
            }
            if (action == android.view.MotionEvent.ACTION_MOVE && drag[0] >= 0) {
                float dx = event.getRawX() - drag[0], dy = event.getRawY() - drag[1];
                if (!moved[0] && Math.hypot(dx, dy) > touchSlop) moved[0] = true;
                if (moved[0]) {
                    v.setX(Math.max(0, Math.min(drag[2] + dx, root.getWidth() - v.getWidth())));
                    v.setY(Math.max(0, Math.min(drag[3] + dy, root.getHeight() - v.getHeight())));
                }
                return true;
            }
            if (action == android.view.MotionEvent.ACTION_UP) {
                if (moved[0]) tpoyPrefs.edit().putFloat("tpoy_menu_x", v.getX()).putFloat("tpoy_menu_y", v.getY()).apply();
                else v.performClick();
                drag[0] = -1f;
                return true;
            }
            if (action == android.view.MotionEvent.ACTION_CANCEL) { drag[0] = -1f; return true; }
            return true;
        });
        // The original root.addView(panel, ...) anchor remains after this insertion.
        """)

# TPOY-FEx: expose the existing safe save-import flow from the in-game T menu.
save_ui = "android/app/src/main/java/dev/nxnative/android/SaveUi.java"
insert_once(save_ui, "    private static Game pendingFor;", "    private static boolean tpoyInstallImport;")
insert_once(save_ui, "    static void importPick(MainActivity a, Game g) {", """    static void importZipPick(MainActivity a, Game g) {
        if (!ready(a, g, "import")) return;
        tpoyInstallImport = true;
        pendingFor = g;
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType("application/zip")
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
        a.startActivityForResult(i, PICK_IMPORT_ZIP);
    }

""")
insert_once(save_ui, "    private static void confirm(MainActivity a, Game g, File from, String what, Runnable after) {", """    static void importBundledZip(MainActivity a, Game g) {
        if (g == null || !"01006A800016E000".equalsIgnoreCase(g.titleId)) {
            a.error("La partida incluida corresponde a Super Smash Bros. Ultimate.");
            return;
        }
        if (!ready(a, g, "install")) return;
        File base = new File(AppStorage.root(a), "save-import");
        File st = new File(base, "bundled-" + stamp());
        run(a, g, "Preparando la partida incluida…", () -> {
            SaveStore.deleteTree(base);
            try (InputStream in = a.getAssets().open("01006A800016E000.zip")) {
                SaveZip.unpack(in, st);
            }
            return SaveZip.importRoot(st);
        }, (r, err) -> {
            if (err != null) {
                SaveStore.deleteTree(st);
                Ui.explain(a, "No se pudo preparar", "La partida incluida no se pudo leer. No se modificó la partida actual.", err)
                        .setPositiveButton("OK", null).show();
                return;
            }
            tpoyInstallImport = true;
            emulator(a, g, (File) r, "la partida incluida", () -> SaveStore.deleteTree(st));
        });
    }

""")
replace_once(save_ui, "    private static void confirm(MainActivity a, Game g, File from, String what, Runnable after) {", "    private static void confirm(MainActivity a, Game g, File from, String what, Runnable after) {\n        boolean tpoyInstall = tpoyInstallImport;\n        tpoyInstallImport = false;")
replace_once(save_ui,
    """    static void importPick(MainActivity a, Game g) {
        if (!ready(a, g, "import")) return;
        new dev.peanuts.ui.Sheet(a).setTitle("Import " + UserSaves.saveOf(a, g, "save") + " from")   // PEANUTS: whose
                .setItems(new String[] {"A .zip (from Back up saves, or a zipped save folder)", "A save folder"}, (d, w) -> {
                    pendingFor = g;
                    if (w == 0) {
                        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                        a.startActivityForResult(i, PICK_IMPORT_ZIP);
                    } else {
                        dev.peanuts.ui.Toasts.makeText(a, "Pick the save folder (the one that holds the save's files)", Toast.LENGTH_LONG).show();
                        a.startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE), PICK_IMPORT_DIR);
                    }
                })
                .setNegativeButton("Cancel", null).show();
    }

    /** MainActivity.onActivityResult: the documents of Back up saves (export) and Import save… */""",
    """    private static void tpoyImportTint(android.view.View v) {
        if (v instanceof android.widget.TextView) ((android.widget.TextView) v).setTextColor(0xFFFFD54F);
        if (v instanceof android.view.ViewGroup) {
            android.view.ViewGroup group = (android.view.ViewGroup) v;
            for (int i = 0; i < group.getChildCount(); i++) tpoyImportTint(group.getChildAt(i));
        }
    }

    private static void styleTpoyImportDialog(AlertDialog d) {
        if (d.getWindow() != null) d.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
        android.view.View decor = d.getWindow() == null ? null : d.getWindow().getDecorView();
        if (decor != null) tpoyImportTint(decor);
        android.widget.ListView list = d.getListView();
        if (list != null) {
            list.setDivider(new android.graphics.drawable.ColorDrawable(0xFF665000));
            list.setDividerHeight(1);
            list.setOnHierarchyChangeListener(new android.view.ViewGroup.OnHierarchyChangeListener() {
                @Override public void onChildViewAdded(android.view.View parent, android.view.View child) { tpoyImportTint(child); }
                @Override public void onChildViewRemoved(android.view.View parent, android.view.View child) {}
            });
        }
    }

    static void importPicked(MainActivity a, Game g, Uri doc, boolean tree) {
        if (!ready(a, g, "import")) return;
        stage(a, g, doc, tree);
    }

    static void importPick(MainActivity a, Game g) {
        if (!ready(a, g, "import")) return;
        AlertDialog importDialog = new dev.peanuts.ui.Sheet(a).setTitle("Import Save")
                .setItems(new String[] {"Save Zip", "Folder"}, (d, w) -> {
                    pendingFor = g;
                    if (w == 0) {
                        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                        a.startActivityForResult(i, PICK_IMPORT_ZIP);
                    } else {
                        dev.peanuts.ui.Toasts.makeText(a, "Pick the save folder", Toast.LENGTH_LONG).show();
                        a.startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE), PICK_IMPORT_DIR);
                    }
                }).setNegativeButton("Cancelar", null).show();
        styleTpoyImportDialog(importDialog);
    }

    /** MainActivity.onActivityResult: the documents of Back up saves (export) and Import save… */""")
# When the game exits for an import, resume the launcher and open its existing SaveUi picker.
main_activity = "android/app/src/main/java/dev/nxnative/android/MainActivity.java"
replace_once(main_activity,
    "        resumed = true;\n        if (gameBox != null && Game.load(this).size() != games.size()) refresh();",
    """        resumed = true;
        android.content.SharedPreferences tpoyImport = getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS);
        String pickedSaveUri = tpoyImport.getString("tpoy_import_save_uri", null);
        if (pickedSaveUri != null) {
            boolean pickedTree = tpoyImport.getBoolean("tpoy_import_save_tree", false);
            Game importGame = new Game(
                    tpoyImport.getString("tpoy_import_save_title", ""),
                    tpoyImport.getString("tpoy_import_save_name", "Game"),
                    tpoyImport.getString("tpoy_import_save_game", ""),
                    tpoyImport.getString("tpoy_import_save_pack", ""));
            tpoyImport.edit().remove("tpoy_import_save_uri").remove("tpoy_import_save_tree").commit();
            android.net.Uri pickedUri = android.net.Uri.parse(pickedSaveUri);
            new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(
                    () -> { if (!isFinishing()) SaveUi.importPicked(this, importGame, pickedUri, pickedTree); }, 650);
        }
        android.content.SharedPreferences tpoyShaderRestart = getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS);
        if (tpoyShaderRestart.getBoolean("tpoy_restart_after_shader", false)) {
            tpoyShaderRestart.edit().remove("tpoy_restart_after_shader").commit();
            new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(
                    () -> { if (!isFinishing()) dev.peanuts.ui.Library.playLatestReady(this); }, 900);
        }
        if (gameBox != null && Game.load(this).size() != games.size()) refresh();""")

# TPOY-FEx: simplify the All files access prompt to its two Spanish actions.
replace_once(main,
    """    boolean needAccess() {
        if (Environment.isExternalStorageManager()) return false;
        new dev.peanuts.ui.Sheet(this).setTitle("Allow file access").setMessage("The app needs All files access to read your game dump. Allow it, then come back.")
                .setPositiveButton("Open settings", (d, w) -> openAccessSettings()).setNegativeButton("Cancel", null).show();
        return true;
    }""",
    """    boolean needAccess() {
        if (Environment.isExternalStorageManager()) return false;
        new dev.peanuts.ui.Sheet(this).setTitle(null)
                .setPositiveButton("Abrir ajustes", (d, w) -> openAccessSettings())
                .setNegativeButton("Más tarde", null).show();
        return true;
    }""")

# TPOY-FEx: transparent overlay, battery temperature only, and green readings.
hud = "android/app/src/main/java/dev/peanuts/overlay/Hud.java"
replace_once(hud,
    """        android.graphics.drawable.Drawable now = view.getBackground();
        if ((pill || table) && !(now instanceof PillBg && ((PillBg) now).radius == radius)) view.setBackground(new PillBg(radius));
        else if (!pill && !table && now instanceof PillBg) {
            android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
            bg.setColor(0x80000000);
            bg.setCornerRadius(3 * dp);
            view.setBackground(bg);
        }""",
    """        view.setBackgroundColor(android.graphics.Color.TRANSPARENT);""")
# FPS text color is already set to green by the earlier TPOY-FEx patch above.
replace_once(hud,
    '            s.setSpan(new ChipSpan(col), 0, s.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);',
    '            // TPOY-FEx: no colored chip background behind FPS text.')
replace_once(hud,
    """                put(d, (lv > 0 && !Float.isNaN(batTemp) ? String.format(Locale.ROOT, "%.0f° ", batTemp) : "") + batLevel + "%" + FrameStats.powerText(w, charging), secondary(lv), SECONDARY_SIZE, false);""",
    """                put(d, Float.isNaN(batTemp) ? "--°" : String.format(Locale.ROOT, "%.0f°", batTemp), 0xFF00C853, SECONDARY_SIZE, false);""")

controls_painter = "android/app/src/main/java/dev/nxnative/android/ControlsPainter.java"
replace_once(controls_painter,
    """    /** The show / hide button: the same look, quieter; on: the controls are shown (a pad outline), off: hidden (struck through) */
    void toggle(Canvas c, float x, float y, float r, boolean on) {
        float t = on ? 1f : 0.7f;
        fill.setShader(null);
        fill.setShadowLayer(0, 0, 0, 0);
        fill.setColor(argb(0.38f * t, Colors.DARK));
        c.drawCircle(x, y, r, fill);
        edge.setColor(argb(0.22f * t, 0xFFFFFF));
        c.drawCircle(x, y, r, edge);
        bar.setColor(argb(0.75f * t, 0xFFFFFF));
        bar.setStrokeWidth(Math.max(1.5f, 1.4f * dp));
        rect.set(x - r * 0.55f, y - r * 0.28f, x + r * 0.55f, y + r * 0.32f);
        c.drawRoundRect(rect, r * 0.28f, r * 0.28f, bar);
        if (!on) c.drawLine(x - r * 0.6f, y + r * 0.6f, x + r * 0.6f, y - r * 0.6f, bar);
    }""",
    """    /** TPOY-FEx: the show/hide control uses a clear X symbol. */
    void toggle(Canvas c, float x, float y, float r, boolean on) {
        float t = on ? 1f : 0.7f;
        fill.setShader(null);
        fill.setShadowLayer(0, 0, 0, 0);
        fill.setColor(argb(0.38f * t, Colors.DARK));
        c.drawCircle(x, y, r, fill);
        edge.setColor(argb(0.22f * t, 0xFFFFFF));
        c.drawCircle(x, y, r, edge);
        bar.setColor(argb(0.95f * t, 0xFFFFFF));
        bar.setStrokeWidth(Math.max(2f, 2f * dp));
        float k = r * 0.34f;
        c.drawLine(x - k, y - k, x + k, y + k, bar);
        c.drawLine(x + k, y - k, x - k, y + k, bar);
    }""")

# TPOY-FEx: the folder/firmware access popup keeps only Later and Open settings, in Spanish.
lib_settings = "android/app/src/main/java/dev/peanuts/ui/LibrarySettings.java"
replace_once(lib_settings,
    """    static void askAccess(Activity a, String why) {
        new Sheet(a).setTitle("Allow file access").setMessage(why).setPositiveButton("Open settings", (d, w) -> openAccessSettings(a)).setNegativeButton("Later", null).show();
    }""",
    """    static void askAccess(Activity a, String why) {
        new Sheet(a).setTitle(null)
                .setPositiveButton("Abrir ajustes", (d, w) -> openAccessSettings(a))
                .setNegativeButton("Más tarde", null).show();
    }""")

# TPOY-FEx: minimal control editor and graphite/blue-violet controller skin.
def replace_region(path: str, start: str, end: str, replacement: str) -> None:
    p = ROOT / path
    source = p.read_text(encoding="utf-8")
    if source.count(start) != 1 or source.count(end) != 1:
        raise SystemExit(f"Expected unique method boundaries in {path}: {start!r} / {end!r}")
    a = source.index(start)
    b = source.index(end, a)
    if b <= a:
        raise SystemExit(f"Invalid method boundaries in {path}")
    p.write_text(source[:a] + replacement + "\n\n" + source[b:], encoding="utf-8")

touch_controls = "android/app/src/main/java/dev/nxnative/android/TouchControls.java"
replace_once(touch_controls,
    '        editor = new EditorModel(start(), prefs().getBoolean("grid", ControllerSettings.GRID));',
    '        editor = new EditorModel(start(), false);\n        editor.grid = false;')
# TOOL and BAR are already translated by the earlier line-based editor localization.
# Do not replace their upstream English declarations a second time; keep the
# localized TOOL labels and the compact +/- sizing bar.

# No two-finger pinch resizing: size changes only with the visible − / + controls.
replace_once(touch_controls,
    """            case MotionEvent.ACTION_POINTER_DOWN:
                if (dragI >= 0 && pinchId < 0) {   // a second finger: the control's size
                    int j = e.findPointerIndex(dragId);
                    if (j < 0) return true;
                    pinchId = id; pinchD0 = (float) Math.hypot(x - e.getX(j), y - e.getY(j)); pinchS0 = editor.get(dragI).size;
                    if (!moved) { moved = true; editor.begin(); }
                }
                return true;""",
    """            case MotionEvent.ACTION_POINTER_DOWN:
                return true;""")
replace_once(touch_controls,
    """                if (pinchId >= 0) {
                    int q = e.findPointerIndex(pinchId);
                    if (q >= 0 && pinchD0 > 0) editor.setSize(dragI, pinchS0 * (float) Math.hypot(mx - e.getX(q), my - e.getY(q)) / pinchD0);
                } else if (dragI >= 0) {
                    editor.moveTo(dragI, startX + (mx - downX) / w, startY + (my - downY) / h, w, h, gridDp * getResources().getDisplayMetrics().density);
                } else {""",
    """                if (dragI >= 0) {
                    editor.moveTo(dragI, startX + (mx - downX) / w, startY + (my - downY) / h, w, h, 0);
                } else {""")

replace_region(touch_controls,
    "    private void drawEditor(Canvas c, float dp) {",
    "    /** A button of the editor:",
    """    private void drawEditor(Canvas c, float dp) {
        int w = getWidth();
        float u = unit(), m = 14 * u, bw = Math.min(76 * u, w - 2 * m), bh = 36 * u;
        // The editor is deliberately clean: no grid, guide lines, selection rings or yellow accents.
        if (editor.barOpen()) {
            drawBar(c, u);
            return;
        }
        for (int k = 0; k < tool.length; k++) tool[k] = null;
        if (tool[T_DONE] == null) tool[T_DONE] = new RectF();
        tool[T_DONE].set(w - m - bw, m, w - m, m + bh);
        drawButton(c, tool[T_DONE], "Listo", 0, u);
    }""")

replace_region(touch_controls,
    "    private float drawBar(Canvas c, float u) {",
    "    // ---- Settings: opacity, size and the haptic tick, kept in the app's preferences ----",
    """    private float drawBar(Canvas c, float u) {
        int w = getWidth(), h = getHeight();
        ControlsDoc.Control ctl = editor.get(editor.selected());
        float m = 14 * u, gap = 12 * u, bw = 124 * u, bh = 46 * u;
        float left = (w - (2 * bw + gap)) / 2;
        float top = ctl.y * h > h / 2f ? m : h - m - bh;
        bar.set(left, top, left + 2 * bw + gap, top + bh);
        fill.setColor(Color.argb(220, 24, 26, 32));
        fill.setShadowLayer(8 * u, 0, 3 * u, Color.argb(150, 0, 0, 0));
        c.drawRoundRect(bar, 12 * u, 12 * u, fill);
        fill.setShadowLayer(0, 0, 0, 0);
        for (int b = 0; b < 2; b++) if (barBtn[b] == null) barBtn[b] = new RectF();
        barBtn[0].set(left + 8 * u, top + 6 * u, left + 8 * u + bw - 4 * u, top + bh - 6 * u);
        barBtn[1].set(left + bw + gap + 4 * u, top + 6 * u, left + 2 * bw + gap - 8 * u, top + bh - 6 * u);
        drawButton(c, barBtn[0], "−", 0, u);
        drawButton(c, barBtn[1], "+", 0, u);
        slider.setEmpty();
        for (int b = 2; b < barBtn.length; b++) if (barBtn[b] != null) barBtn[b].setEmpty();
        return top + bh + 12 * u;
    }""")

replace_region(touch_controls,
    "    private void barTouch(float x, float y) {",
    "    /** A control's own opacity in the Look sheet:",
    """    private void barTouch(float x, float y) {
        int selected = editor.selected();
        int which = barBtn[0] != null && barBtn[0].contains(x, y) ? 0
                : barBtn[1] != null && barBtn[1].contains(x, y) ? 1 : -1;
        if (which < 0) { editor.okBar(); saveEdits(); invalidate(); return; }
        if (haptics) performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
        editor.setSize(selected, editor.get(selected).size + (which == 0 ? -0.1f : 0.1f));
        relayout();
        saveEdits();
    }""")

# Remove editor background grid and picture outline.
replace_once(touch_controls,
    """        if (sample != null && editing) {   // Settings' full-screen editor: a dark grid of Grid size, and the picture's place outlined (drawEditor)
            c.drawColor(Color.rgb(16, 17, 20));
            if (backdrop != null) drawBackdrop(c);   // the grid over it
            float g = gridDp * getResources().getDisplayMetrics().density, sw0 = line.getStrokeWidth();
            line.setColor(Color.argb(40, 255, 255, 255)); line.setStrokeWidth(1);
            for (float gx = g; gx < getWidth(); gx += g) c.drawLine(gx, 0, gx, getHeight(), line);
            for (float gy = g; gy < getHeight(); gy += g) c.drawLine(0, gy, getWidth(), gy, line);
            line.setStrokeWidth(sw0);
        } else if (sample != null) {""",
    """        if (sample != null && editing) {
            c.drawColor(Color.rgb(10, 11, 15));
            if (backdrop != null) drawBackdrop(c);
        } else if (sample != null) {""")

# Controller palette: graphite controls, subtle dark edge, white lettering, blue-violet pressed feedback.
controls_painter = "android/app/src/main/java/dev/nxnative/android/ControlsPainter.java"
replace_once(controls_painter,
    '    private float fillA(int rgb) { return Math.min(0.78f, (rgb == Colors.NONE ? 0.72f : 1.10f) * opacity); }',
    '    private float fillA(int rgb) { return Math.min(0.96f, 0.96f * opacity); }')
replace_once(controls_painter,
    """    private void base(int rgb, boolean held) {
        fill.setShader(null);
        fill.setColor(held ? argb(0.93f * clear(), 0xFFFFFF) : argb(fillA(rgb), rgb == Colors.NONE ? Colors.DARK : rgb));
        fill.setShadowLayer(1.0f * dp, 0, 0.6f * dp, argb(0.24f * Math.min(1, opacity / 0.7f), 0));
        edge.setColor(argb(0.68f * clear(), 0xFFFFFF));
    }""",
    """    private void base(int rgb, boolean held) {
        fill.setShader(null);
        fill.setColor(held ? argb(0.98f * clear(), 0x625BFF) : argb(fillA(rgb), 0x242630));
        fill.setShadowLayer(held ? 3.2f * dp : 4.0f * dp, 0, 2.0f * dp,
                argb(held ? 0.48f * clear() : 0.58f * Math.min(1, opacity / 0.7f), 0));
        edge.setColor(argb(0.34f * clear(), 0x777D8C));
        edge.setStrokeWidth(1.25f * dp);
    }""")
replace_once(controls_painter,
    '    private int inkFor(int rgb, boolean held) { return held || Colors.darkInk(rgb) ? argb(0.95f * clear(), DARK_INK) : argb(0.95f * clear(), 0xFFFFFF); }',
    '    private int inkFor(int rgb, boolean held) { return argb(0.98f * clear(), 0xFFFFFF); }')
replace_once(controls_painter,
    '        fill.setColor(argb(0.6f * clear(), 0xFFFFFF));',
    '        fill.setColor(argb(0.98f * clear(), 0x625BFF));')
replace_all_lines_containing(controls_painter,
    'fill.setColor(argb(0.93f * clear(), 0xFFFFFF));',
    '                fill.setColor(argb(0.98f * clear(), 0x625BFF));')
replace_once(controls_painter,
    '        if (held) { top = 0xFFFFFF; bottom = 0xCFCFD6; }',
    '        if (held) { top = 0x817BFF; bottom = 0x4C45D8; }')
replace_once(touch_controls,
    '                painter.dpad(c, cx[i], cy[i], r[i], dir, rgb, ControlsDoc.CROSS.equals(list.get(src[i]).style));',
    '                painter.dpad(c, cx[i], cy[i], r[i], dir, rgb, true);')


# TPOY-FEx follow-up: black/yellow firmware panel and in-game control transparency.
lib_settings = "android/app/src/main/java/dev/peanuts/ui/LibrarySettings.java"
replace_once(lib_settings,
    '''        // TPOY-FEx: compact choices only; preserve the original folder and ZIP pickers.
        box.row(new PUi.Setting(a, "📁", "Folder", v -> { d[0].dismiss(); pickFolder(a, REQ_FIRMWARE, "Pick your firmware folder"); }).chevron(a).view);
        box.row(new PUi.Setting(a, "🗜️", "Zip", v -> { d[0].dismiss(); pickFile(a, REQ_FIRMWARE_ZIP, "Pick your firmware zip", "application/zip"); }).chevron(a).view);
        d[0] = PUi.sheet(a, "Firmware", box).setPositiveButton("Cancel", null).show();''',
    '''        // TPOY-FEx: folder-only firmware picker.
        box.row(new PUi.Setting(a, "📁", "Folder", v -> { d[0].dismiss(); pickFolder(a, REQ_FIRMWARE, "Selecciona la carpeta del firmware"); }).chevron(a).view);
        d[0] = PUi.sheet(a, "Firmware", box).setPositiveButton("Cancelar", null).show();''')
replace_once(lib_settings,
    'w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.WHITE));',
    'w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.BLACK));')
replace_once(lib_settings,
    'w.setLayout(Math.max(240, width), android.view.ViewGroup.LayoutParams.WRAP_CONTENT);',
    'w.setLayout(Math.min(width, (int)(a.getResources().getDisplayMetrics().density * 320)), android.view.ViewGroup.LayoutParams.WRAP_CONTENT);')
replace_once(lib_settings,
    'v.setBackgroundColor(android.graphics.Color.WHITE);',
    'v.setBackgroundColor(android.graphics.Color.BLACK);')
replace_once(lib_settings,
    't.setTextColor(android.graphics.Color.BLACK);',
    't.setTextColor(0xFFFFD54F);')
replace_once(lib_settings,
    'if (b != null) b.setTextColor(android.graphics.Color.BLACK);',
    'if (b != null) b.setTextColor(0xFFFFD54F);')

game_activity = "android/app/src/main/java/dev/nxnative/android/GameActivity.java"
replace_once("android/app/src/main/java/dev/nxnative/android/TouchControls.java",
    "    private void readPrefs() {",
    """    void setTPOYOpacity(float value) {
        float amount = Math.max(0.10f, Math.min(1.0f, value));
        setAlpha(amount);
        invalidate();
    }

    private void readPrefs() {""")

# TPOY-FEx: apply saved controller visibility and opacity at game startup.
replace_once(game_activity,
    '        android.content.SharedPreferences tpoyPrefs = getSharedPreferences("launcher", MODE_PRIVATE);',
    '''        android.content.SharedPreferences tpoyPrefs = getSharedPreferences("launcher", MODE_PRIVATE);
        controls.setVisibility(tpoyPrefs.getBoolean("tpoy_controls_visible", true) ? View.VISIBLE : View.GONE);
        controls.setTPOYOpacity(tpoyPrefs.getFloat("tpoy_controls_opacity", 0.70f));''')
# Removed the obsolete floating toggle by patching only its draw/touch hook, not shared preference reads.
replace_once("android/app/src/main/java/dev/nxnative/android/TouchControls.java",
    """        boolean on = active();
        if (button) painter.toggle(c, tx, ty, tr, on);
        if (!on) return;
        drawControls(c);""",
    """        boolean on = active();
        if (!on) return;
        drawControls(c);""")

# TPOY-FEx: the Resume build confirmation is compact, black/yellow and action-only.
replace_once("android/app/src/ondevice/java/dev/nxnative/android/Ondevice.java",
    """        void confirm(String t, String msg, String yes, Runnable r) {
            new dev.peanuts.ui.Sheet(a).setTitle(t).setMessage(msg).setPositiveButton(yes, (d, w) -> r.run()).setNegativeButton("Cancel", null).show();
        }""",
    """        void confirm(String t, String msg, String yes, Runnable r) {
            AlertDialog dialog = new dev.peanuts.ui.Sheet(a).setTitle(null)
                    .setPositiveButton("Reanudar", (d, w) -> r.run())
                    .setNegativeButton("Cancelar", null).create();
            dialog.setOnShowListener(shown -> {
                android.view.Window window = dialog.getWindow();
                if (window != null) {
                    window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
                    window.setLayout(Math.min((int)(a.getResources().getDisplayMetrics().density * 300),
                            a.getResources().getDisplayMetrics().widthPixels - (int)(a.getResources().getDisplayMetrics().density * 48)),
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT);
                }
                for (int which : new int[] {AlertDialog.BUTTON_POSITIVE, AlertDialog.BUTTON_NEGATIVE}) {
                    Button action = dialog.getButton(which);
                    if (action != null) action.setTextColor(0xFFFFD54F);
                }
            });
            dialog.show();
        }""")

# TPOY-FEx: disable per-game launcher shortcuts so long-pressing the app cannot start a game.
shortcuts = "android/app/src/main/java/dev/nxnative/android/Shortcuts.java"
insert_once(shortcuts,
    "    static String id(Game g) {",
    """    static void disableGameShortcuts(android.content.Context context) {
        android.content.pm.ShortcutManager manager = context.getSystemService(android.content.pm.ShortcutManager.class);
        if (manager == null) return;
        try {
            manager.removeAllDynamicShortcuts();
            java.util.List<String> pinned = new java.util.ArrayList<>();
            for (android.content.pm.ShortcutInfo info : manager.getPinnedShortcuts()) pinned.add(info.getId());
            if (!pinned.isEmpty()) manager.disableShortcuts(pinned, "Use Jugar dentro de TPOY-FEx");
        } catch (RuntimeException error) {
            android.util.Log.w("TPOY-FEx", "Could not clear game shortcuts", error);
        }
    }

""")
replace_once(main,
    "        super.onCreate(saved);",
    "        super.onCreate(saved);\n        Shortcuts.disableGameShortcuts(this);")

# TPOY-FEx: keep the T menu and its transparency/visibility controls; Import Save is removed.



# TPOY-FEx: keep drawable/mipmap resources required by the engine and Android UI.
# The Peanuts Native artwork is omitted from the custom home layout; never delete shared resources.

# Replace only the launcher icon reference; preserve every drawable/mipmap used by the app.
import re
manifest = ROOT / "android/app/src/main/AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
# TPOY-FEx: force every declared app Activity to landscape, including Driver, Graphics and Mods.
def lock_activity_landscape(match):
    tag = match.group(0)
    if "android:screenOrientation=" in tag:
        return re.sub(r'android:screenOrientation="[^"]+"', 'android:screenOrientation="landscape"', tag)
    if tag.endswith("/>"):
        return tag[:-2] + ' android:screenOrientation="landscape"/>'
    return tag[:-1] + ' android:screenOrientation="landscape">'
manifest_text = re.sub(r"<activity(?=\s|>)[^>]*>", lock_activity_landscape, manifest_text, flags=re.DOTALL)
manifest_text = re.sub(r'(android:(?:roundIcon|icon)=")[^"]+"',
                       r'\1@android:drawable/sym_def_app_icon"', manifest_text)
manifest.write_text(manifest_text, encoding="utf-8")



# TPOY-FEx: selecting the extracted firmware folder also discovers prod.keys inside it.
# The key file is copied through the existing validator; its contents are never logged.
# The landscape home layout no longer has the legacy standalone ProdKey row.
# Keep this cleanup optional so the patch also works when that row is already absent.
legacy_prodkey_row = """        homeAction(content, "🔑   ProdKey", () -> dev.peanuts.ui.LibrarySettings.pickKeys(this));
"""
if legacy_prodkey_row in main:
    main = main.replace(legacy_prodkey_row, "", 1)
replace_once(lib_settings,
    """        card.addView(keysRow.view);
""",
    "")
replace_once(lib_settings,
    """            case REQ_FIRMWARE:
                PeanutsPrefs.firmwareDir(a, p);""",
    """            case REQ_FIRMWARE:
                File discoveredKeys = findProdKeys(new File(p));
                if (discoveredKeys != null) copyKeys(a, Uri.fromFile(discoveredKeys));
                else Toasts.makeText(a, "No se encontró prod.keys dentro de la carpeta del firmware.", Toast.LENGTH_LONG).show();
                PeanutsPrefs.firmwareDir(a, p);""")
insert_once(lib_settings,
    "    public static boolean result(Activity a, int request, int result, Intent data) {",
    """    private static File findProdKeys(File root) {
        if (root == null || !root.isDirectory()) return null;
        File direct = new File(root, "prod.keys");
        if (direct.isFile()) return direct;
        File[] children = root.listFiles();
        if (children == null) return null;
        for (File child : children) {
            if (child.isFile() && "prod.keys".equalsIgnoreCase(child.getName())) return child;
        }
        for (File child : children) {
            if (child.isDirectory()) {
                File found = findProdKeys(child);
                if (found != null) return found;
            }
        }
        return null;
    }

""")


# A firmware scan produces a local file URI; copyKeys must open it as a FileInputStream.
replace_once(lib_settings,
    """        File tmp = new File(out.getPath() + "." + System.nanoTime() + ".tmp");   // one per pick: two picks at once never share it
        ImporterPort imp = ImporterPort.get();
        // the read too: a provider (a cloud one) can take seconds for the file, on the UI thread an ANR
        new Thread(() -> {
            try (InputStream in = a.getContentResolver().openInputStream(u); OutputStream o = new FileOutputStream(tmp)) {""",
    """        File tmp = new File(out.getPath() + "." + System.nanoTime() + ".tmp");   // one per pick: two picks at once never share it
        ImporterPort imp = ImporterPort.get();
        // the read too: a provider (a cloud one) can take seconds for the file, on the UI thread an ANR
        new Thread(() -> {
            try (InputStream in = ("file".equalsIgnoreCase(u.getScheme()) ? new java.io.FileInputStream(new File(u.getPath())) : a.getContentResolver().openInputStream(u)); OutputStream o = new FileOutputStream(tmp)) {""")


# TPOY-FEx: Home MODS shortcut opens the selected game's Mods & Cheats page.
# Reuse Peanuts Native's per-game CheatsPage and ModImportUi (ZIP / Folder); no separate mod store or shared game directory.
insert_once(main,
    "        bananaTaps(frame);",
    """        if (onHome()) {
            attachTPOYUpscalerButton(frame);
            attachTPOYSaveButton(frame);
            attachTPOYModsButton(frame);
        }
""")
insert_once(main,
    "    private void fixGap(LinearLayout col, int gapDp) {",
    """    private void attachTPOYUpscalerButton(FrameLayout frame) {
        Button upscaler = new Button(this);
        upscaler.setText("GRAFICOS");
        upscaler.setAllCaps(false);
        upscaler.setTextSize(14);
        upscaler.setTypeface(null, android.graphics.Typeface.BOLD);
        upscaler.setTextColor(0xFFFFE7A0);
        upscaler.setShadowLayer(dp(5), 0, 0, 0xFFFFB300);
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xEE071D35);
        bg.setCornerRadius(dp(16));
        bg.setStroke(dp(2), 0xFF55DDF5);
        upscaler.setBackground(bg);
        upscaler.setElevation(dp(8));
        upscaler.setOnClickListener(v -> openTPOYUpscaler());
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(dp(150), dp(48),
                Gravity.BOTTOM | Gravity.START);
        // Positioned in the empty lower-left area shown in the launcher reference,
        // immediately above the existing MODS shortcut.
        lp.setMargins(dp(18), 0, 0, dp(88));
        frame.addView(upscaler, lp);
    }

    private void attachTPOYSaveButton(FrameLayout frame) {
        Button save = new Button(this);
        save.setText("SAVE");
        save.setAllCaps(false);
        save.setTextSize(15);
        save.setTypeface(null, android.graphics.Typeface.BOLD);
        save.setTextColor(0xFFFFD54F);
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xEE071D35);
        bg.setCornerRadius(dp(16));
        bg.setStroke(dp(2), 0xFF55DDF5);
        save.setBackground(bg);
        save.setElevation(dp(8));
        save.setOnClickListener(v -> openTPOYSave());
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(dp(150), dp(50),
                Gravity.BOTTOM | Gravity.START);
        lp.setMargins(dp(18), 0, 0, dp(24));
        frame.addView(save, lp);
    }

    private void openTPOYSave() {
        final List<Game> installed = new ArrayList<>(games);
        if (installed.isEmpty()) {
            Toast.makeText(this, "Primero instala Super Smash Bros. Ultimate.", Toast.LENGTH_LONG).show();
            return;
        }
        if (installed.size() == 1) {
            openTPOYSaveFor(installed.get(0));
            return;
        }
        String[] names = new String[installed.size()];
        for (int i = 0; i < installed.size(); i++) names[i] = installed.get(i).name;
        new AlertDialog.Builder(this).setTitle("Save · Selecciona un juego")
                .setItems(names, (d, which) -> openTPOYSaveFor(installed.get(which)))
                .setNegativeButton("Cancelar", null).show();
    }

    private void openTPOYSaveFor(Game game) {
        if (!"01006A800016E000".equalsIgnoreCase(game.titleId)) {
            Toast.makeText(this, "SAVE está preparado para Super Smash Bros. Ultimate.", Toast.LENGTH_LONG).show();
            return;
        }
        AlertDialog dialog = new AlertDialog.Builder(this)
                .setTitle("SAVE")
                .setMessage("¿Quieres instalar la partida incluida de Super Smash Bros. Ultimate?")
                .setPositiveButton("Instalar", (d, which) -> dev.nxnative.android.SaveUi.importBundledZip(this, game))
                .setNegativeButton("Cancelar", null).create();
        dialog.setOnShowListener(ignored -> {
            if (dialog.getWindow() != null)
                dialog.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
            android.widget.TextView title = dialog.findViewById(getResources().getIdentifier("alertTitle", "id", "android"));
            if (title != null) title.setTextColor(0xFFFFD54F);
            android.widget.Button yes = dialog.getButton(AlertDialog.BUTTON_POSITIVE);
            android.widget.Button no = dialog.getButton(AlertDialog.BUTTON_NEGATIVE);
            if (yes != null) yes.setTextColor(0xFFFFD54F);
            if (no != null) no.setTextColor(0xFFFFD54F);
            android.widget.TextView message = dialog.findViewById(android.R.id.message);
            if (message != null) message.setTextColor(0xFFFFD54F);
        });
        dialog.show();
    }

    private void attachTPOYModsButton(FrameLayout frame) {
        Button mods = new Button(this);
        mods.setText("MODS");
        mods.setAllCaps(false);
        mods.setTextSize(15);
        mods.setTypeface(null, android.graphics.Typeface.BOLD);
        mods.setTextColor(0xFFFFD54F);
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xEE101827);
        bg.setCornerRadius(dp(18));
        bg.setStroke(dp(2), 0xFFFFD54F);
        mods.setBackground(bg);
        mods.setElevation(dp(8));
        mods.setOnClickListener(v -> openTPOYMods());
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(dp(150), dp(50),
                Gravity.BOTTOM | Gravity.END);
        lp.setMargins(0, 0, dp(18), dp(24));
        frame.addView(mods, lp);
    }

    private void openTPOYMods() {
        // Use the launcher's live library list; Game.load() can be stale while the
        // home screen is displaying a game that has just been recopiled/installed.
        final List<Game> installed = new ArrayList<>(games);
        if (installed.isEmpty()) {
            Toast.makeText(this, "Primero recopila o instala un juego.", Toast.LENGTH_LONG).show();
            return;
        }
        if (installed.size() == 1) {
            openTPOYModsFor(installed.get(0));
            return;
        }
        String[] names = new String[installed.size()];
        for (int i = 0; i < installed.size(); i++) names[i] = installed.get(i).name;
        new AlertDialog.Builder(this).setTitle("Mods · Selecciona un juego")
                .setItems(names, (selectionDialog, selectedIndex) -> openTPOYModsFor(installed.get(selectedIndex)))
                .setNegativeButton("Cancelar", null).show();
    }

    private void openTPOYModsFor(Game game) {
        // Show only the compact black Mods panel on top of the launcher.
        // Do not open Peanuts' full game-details/settings page.
        final android.app.Dialog dialog = new android.app.Dialog(this);
        LinearLayout panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setGravity(Gravity.CENTER);
        panel.setPadding(dp(18), dp(18), dp(18), dp(18));
        panel.setBackgroundColor(0xFF000000);

        Button add = new Button(this);
        add.setText("Agregar mods");
        add.setAllCaps(false);
        add.setTextSize(18);
        add.setTypeface(null, android.graphics.Typeface.BOLD);
        add.setTextColor(0xFFFFD54F);
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xFF080808);
        bg.setCornerRadius(dp(14));
        bg.setStroke(dp(2), 0xFFFFD54F);
        add.setBackground(bg);
        add.setOnClickListener(v -> {
            dialog.dismiss();
            dev.peanuts.settings.ModsSection.openImportPicker(
                    this, game.titleId, game.name, game.gameDir, game.packDir);
        });
        panel.addView(add, new LinearLayout.LayoutParams(-1, dp(64)));
        dialog.setContentView(panel);
        dialog.setCancelable(true);
        dialog.show();
        android.view.Window window = dialog.getWindow();
        if (window != null) {
            window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
            int available = getResources().getDisplayMetrics().widthPixels - dp(48);
            window.setLayout(Math.min(dp(560), available), android.view.WindowManager.LayoutParams.WRAP_CONTENT);
        }
    }

""")


# TPOY-FEx: dedicated Mods-only screen, black/yellow theme, original Peanuts Native ZIP/Folder importer.

cheats_page = "android/app/src/main/java/dev/peanuts/mods/CheatsPage.java"
mod_import_ui = "android/app/src/main/java/dev/peanuts/mods/ModImportUi.java"
mods_section = "android/app/src/main/java/dev/peanuts/settings/ModsSection.java"

insert_once(cheats_page,
    "    private static Game openFor;",
    """    private static boolean tpoyModsOnly;
""")
insert_once(cheats_page,
    "    static void open(Activity a, Game g, String which, Runnable again) {",
    """    /** TPOY-FEx: open only this game's Mods section, without the Cheats tab. */
    public static void openModsOnly(Activity a, String titleId, String name, String gameDir, String packDir, Runnable again) {
        tpoyModsOnly = true;
        open(a, new Game(titleId, name, gameDir, packDir), MODS, again);
    }

    private static void modsOnlyPage(Activity a, LinearLayout content, Game g, boolean own) {
        // TPOY-FEx: show only one black/yellow Add mods action. No game art,
        // game name/version, Play button, counts, installed-mod list or Cheats tab.
        content.removeAllViews();
        content.setBackgroundColor(0xFF000000);
        LinearLayout shell = new LinearLayout(a);
        shell.setOrientation(LinearLayout.VERTICAL);
        shell.setGravity(android.view.Gravity.CENTER);
        shell.setPadding(PUi.dp(a, 20), PUi.dp(a, 20), PUi.dp(a, 20), PUi.dp(a, 20));
        shell.setBackgroundColor(0xFF000000);
        android.widget.Button add = new android.widget.Button(a);
        add.setText("Agregar mods");
        add.setAllCaps(false);
        add.setTextColor(0xFFFFD54F);
        add.setTextSize(18);
        add.setTypeface(null, android.graphics.Typeface.BOLD);
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xFF080808);
        bg.setCornerRadius(PUi.dp(a, 14));
        bg.setStroke(PUi.dp(a, 2), 0xFFFFD54F);
        add.setBackground(bg);
        add.setOnClickListener(v -> dev.peanuts.settings.ModsSection.openImportPicker(
                a, g.titleId, g.name, g.gameDir, g.packDir));
        shell.addView(add, new LinearLayout.LayoutParams(-1, PUi.dp(a, 64)));
        content.addView(shell, new LinearLayout.LayoutParams(-1, -1));
    }

    private static void styleTPOYMods(View view) {
        if (view instanceof TextView) ((TextView) view).setTextColor(0xFFFFD54F);
        if (view instanceof android.widget.Button) {
            android.widget.Button b = (android.widget.Button) view;
            b.setTextColor(0xFFFFD54F);
            android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
            bg.setColor(0xFF080808);
            bg.setCornerRadius(PUi.dp(view.getContext(), 12));
            bg.setStroke(PUi.dp(view.getContext(), 1), 0xFFFFD54F);
            b.setBackground(bg);
        } else if (view instanceof LinearLayout || view instanceof android.widget.FrameLayout) {
            view.setBackgroundColor(0xFF000000);
        }
        if (view instanceof ViewGroup) for (int i = 0; i < ((ViewGroup) view).getChildCount(); i++)
            styleTPOYMods(((ViewGroup) view).getChildAt(i));
    }

""")
replace_once(cheats_page,
    "    private static void page(Activity a, LinearLayout content, Game g, boolean own) {",
    """    private static void page(Activity a, LinearLayout content, Game g, boolean own) {
        if (tpoyModsOnly) { modsOnlyPage(a, content, g, own); return; }""")
# openTPOYModsFor() above already calls openModsOnly(); no second replacement needed.
insert_once(mods_section,
    "    private void render() {",
    """    /** TPOY-FEx: compact page retaining installed mod rows and their delete controls. */
    public static View viewForTPOYLauncher(Activity a, String titleId, String gameName, String gameDir, String packDir) {
        ModsSection section = new ModsSection(a, new SectionUi(a), titleId, gameName, gameDir, packDir);
        section.ownInstall = true;
        section.tpoyLauncherOnly = true;
        current = section;
        section.checkKits();
        section.autoBuild();
        section.offerConvert();
        return section.body;
    }

""")
insert_once(mods_section,
    "    private boolean ownInstall = true;",
    "    private boolean tpoyLauncherOnly = false;\n")
replace_once(mods_section,
    "        View get = dev.peanuts.ui.ModCatalogUi.row(a, (value, tap) -> icon(ui.setting(\"\", \"Get mods\", value, tap), \"download\"), titleId, gameName, game == null ? null : game.getPath(),\n                pack.getPath(), ModStore.gameDir(ModRuntime.modsRoot(home), titleId), importTitle == null && deleteTitle == null);",
    "        View get = dev.peanuts.ui.ModCatalogUi.row(a, (value, tap) -> icon(ui.setting(\"\", \"Get mods\", value, tap), \"download\"), titleId, gameName, game == null ? null : game.getPath(),\n                pack.getPath(), ModStore.gameDir(ModRuntime.modsRoot(home), titleId), importTitle == null && deleteTitle == null);\n        if (!tpoyLauncherOnly && get != null) body.addView(get, SectionUi.lp(0, 0));")
replace_once(mods_section, "        if (mods.size() > 1) {", "        if (!tpoyLauncherOnly && mods.size() > 1) {")
# Keep Peanuts Native's buildRows(mods) logic enabled for code mods.
# The upstream Install mod… button is kept as-is; the TPOY page retains its native importer.

insert_once(mods_section,
    "    private void install() {",
    """    /** TPOY-FEx: Home's MODS button opens Peanuts Native's original ZIP / Folder picker directly. */
    public static void openImportPicker(Activity a, String titleId, String gameName, String gameDir, String packDir) {
        ModsSection section = new ModsSection(a, new SectionUi(a), titleId, gameName, gameDir, packDir);
        section.ownInstall = true;
        current = section;
        section.install();
    }

""")
replace_once(mods_section,
    'ui.button("Install mod…", SectionUi.PRIMARY, v -> install())',
    'ui.button("Agregar mods", SectionUi.PRIMARY, v -> install())')
replace_once(mod_import_ui,
    """box.text("Pick the mod's folder (with romfs/exefs inside, or an Atmosphère-layout folder), or its zip. "
                + "No mod is downloaded or checked against a catalog, only files already on this device are added.");""",
    '')
replace_once(mod_import_ui,
    'row(a, "📁", "Folder", v -> { d[0].dismiss(); onFolder.run(); })',
    'row(a, "📁", "Folder", v -> { d[0].dismiss(); onFolder.run(); })')
replace_once(mod_import_ui,
    'row(a, "🗜️", "Zip file", v -> { d[0].dismiss(); onZip.run(); })',
    'row(a, "🗜️", "ZIP", v -> { d[0].dismiss(); onZip.run(); })')
replace_once(mod_import_ui,
    'd[0] = sheet(a, "Install mod", box);\n        d[0].show();',
    """d[0] = sheet(a, "Agregar mods", box);
        d[0].setOnShowListener(shown -> {
            android.view.Window w = d[0].getWindow();
            if (w != null) w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
            styleTPOYModDialog(d[0].getWindow() == null ? box : d[0].getWindow().getDecorView());
            for (int which : new int[] {android.app.AlertDialog.BUTTON_POSITIVE, android.app.AlertDialog.BUTTON_NEGATIVE}) {
                android.widget.Button b = d[0].getButton(which);
                if (b != null) b.setTextColor(0xFFFFD54F);
            }
        });
        d[0].show();""")
insert_once(mod_import_ui,
    "    public static void pickFolder(Activity a, int request) {",
    """    private static void styleTPOYModDialog(android.view.View v) {
        if (v instanceof android.widget.TextView) ((android.widget.TextView) v).setTextColor(0xFFFFD54F);
        if (v instanceof android.view.ViewGroup) {
            v.setBackgroundColor(0xFF000000);
            android.view.ViewGroup g = (android.view.ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) styleTPOYModDialog(g.getChildAt(i));
        }
    }

""")

replace_once(cheats_page,
    """    private static void close() {
        openFor = null;
        leaveGet();""",
    """    private static void close() {
        openFor = null;
        tpoyModsOnly = false;
        leaveGet();""")


# TPOY-FEx: this launcher accepts and prepares only Super Smash Bros. Ultimate.
# The APK build also passes -PnxGames with this one profile; these runtime checks
# prevent imports, copied folders and the home launcher from accepting another title.
SMASH_ULTIMATE_ID = "01006A800016E000"

replace_once(main,
    "    private static final int PICK_GAME = 1, PICK_PACK = 2, PICK_DLL = 3, PICK_DRIVER = 4, PICK_NUP = 5, PICK_NUP_HERE = 6;",
    "    private static final String TPOY_ONLY_TITLE_ID = \"" + SMASH_ULTIMATE_ID + "\";\n    private static final int PICK_GAME = 1, PICK_PACK = 2, PICK_DLL = 3, PICK_DRIVER = 4, PICK_NUP = 5, PICK_NUP_HERE = 6;")
replace_once(main,
    """        games.clear();
        games.addAll(Game.load(this));
        refreshTpoyPlayButton();""",
    """        games.clear();
        for (Game g : Game.load(this)) {
            if (TPOY_ONLY_TITLE_ID.equalsIgnoreCase(g.titleId)) games.add(g);
        }
        refreshTpoyPlayButton();""")
insert_once(main,
    "                List<String> members = Pack.nupMembers(g);",
    """                if (!TPOY_ONLY_TITLE_ID.equalsIgnoreCase(k.id)) {
                    k.error = "Este launcher solo acepta Super Smash Bros. Ultimate (Title ID " + TPOY_ONLY_TITLE_ID + ").";
                    continue;
                }
""")
replace_once(main,
    "                for (int m = 1; m < members.size(); m++) {",
    """                for (int m = 1; m < members.size(); m++) {
                    if (!TPOY_ONLY_TITLE_ID.equalsIgnoreCase(members.get(m))) continue;""")
replace_once(game_copy,
    "final class GameCopy {\n    private GameCopy() {}",
    "final class GameCopy {\n    private static final String TPOY_ONLY_TITLE_ID = \"" + SMASH_ULTIMATE_ID + "\";\n    private GameCopy() {}")
replace_once(game_copy,
    """                if (!part.renameTo(dest)) throw new IOException("cannot rename " + part + " to " + dest);
                done = dest;
                Prefs.of(a).edit().putString("copied_from_" + dest.getName(), u.toString()).commit();""",
    """                if (!part.renameTo(dest)) throw new IOException("cannot rename " + part + " to " + dest);
                String copiedTitleId = Pack.titleIdOf(dest);
                if (!TPOY_ONLY_TITLE_ID.equalsIgnoreCase(copiedTitleId)) {
                    deleteTree(dest);
                    throw new IOException("Solo se permite copiar Super Smash Bros. Ultimate (Title ID " + TPOY_ONLY_TITLE_ID + ").");
                }
                done = dest;
                Prefs.of(a).edit().putString("copied_from_" + dest.getName(), u.toString()).commit();""")
replace_once(library,
    """            if (r.status() != READY || r.game == null) continue;
            if (id == null || id.equalsIgnoreCase(r.id())) return true;""",
    """            if (r.status() != READY || r.game == null) continue;
            if (TPOY_ONLY_TITLE_ID.equalsIgnoreCase(r.id()) && (id == null || id.equalsIgnoreCase(r.id()))) return true;""")
replace_once(library,
    """        for (Row r : l.rows()) if (r.status() == READY && r.game != null) return true;""",
    """        for (Row r : l.rows()) if (TPOY_ONLY_TITLE_ID.equalsIgnoreCase(r.id()) && r.status() == READY && r.game != null) return true;""")
replace_once(library,
    """                if (id.equalsIgnoreCase(r.id()) && r.status() == READY && r.game != null) {""",
    """                if (TPOY_ONLY_TITLE_ID.equalsIgnoreCase(r.id()) && id.equalsIgnoreCase(r.id()) && r.status() == READY && r.game != null) {""")
replace_once(library,
    """        if (id != null) {
            for (Row r : readyRows) {
                if (TPOY_ONLY_TITLE_ID.equalsIgnoreCase(r.id()) && id.equalsIgnoreCase(r.id()) && r.status() == READY && r.game != null) {""",
    """        if (TPOY_ONLY_TITLE_ID.equalsIgnoreCase(id)) {
            for (Row r : readyRows) {
                if (TPOY_ONLY_TITLE_ID.equalsIgnoreCase(r.id()) && id.equalsIgnoreCase(r.id()) && r.status() == READY && r.game != null) {""")
# Keep the existing fallback, but restrict it to the one allowed title.
replace_once(library,
    """            if (r.status() == READY && r.game != null) {
                saveTPOYReady(a, r.id());""",
    """            if (TPOY_ONLY_TITLE_ID.equalsIgnoreCase(r.id()) && r.status() == READY && r.game != null) {
                saveTPOYReady(a, r.id());""")

# TPOY-FEx: remove the upstream Peanuts Native build tag from exported readiness reports.
replace_once("android/app/src/main/java/dev/nxnative/android/ReadinessActivity.java",
    'return "nxnative readiness report: " + Prefs.buildTag(c) + "\\nSigner: "',
    'return "Super Smash Bros. Ultimate readiness report\\nSigner: "')

# TPOY-FEx: the invalid-keys notice is intentionally a compact Continue-only dialog.
replace_once("android/app/src/main/java/dev/peanuts/ui/LibrarySettings.java",
    'new Sheet(a).setTitle("Library").setMessage(msg).setPositiveButton("OK", null).show();',
    'new Sheet(a).setPositiveButton("Continuar", null).show();')

# TPOY-FEx: app dialogs use the black/yellow launcher palette.
replace_once("android/app/src/main/java/dev/peanuts/ui/Sheet.java",
    """        d.show();
        Window w = d.getWindow();
        if (w != null) dev.nxnative.android.PadFocus.watch(w);""",
    """        d.show();
        Window w = d.getWindow();
        if (w != null) {
            w.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
            tintTPOYDialog(d.getWindow().getDecorView());
            dev.nxnative.android.PadFocus.watch(w);
        }""")
insert_once("android/app/src/main/java/dev/peanuts/ui/Sheet.java",
    "    /** A dialog's title changes while it shows (a slider's value in it, a download that starts) */",
    """    /** TPOY-FEx: black dialog surface and yellow text, including buttons and custom titles. */
    private static void tintTPOYDialog(View v) {
        if (v instanceof TextView) ((TextView) v).setTextColor(0xFFFFD54F);
        if (v instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) v;
            for (int i = 0; i < group.getChildCount(); i++) tintTPOYDialog(group.getChildAt(i));
        }
    }

    /** A dialog's title changes while it shows (a slider's value in it, a download that starts) */""")

# TPOY-FEx: replace upstream build tag in every app log / build header.
replace_once("android/app/src/main/java/dev/nxnative/android/Prefs.java",
    "static String buildTag(Context ctx) { return Signer.tag(buildTag(), false, signers(ctx)); }",
    'static String buildTag(Context ctx) { return "Super Smash Bros. Ultimate"; }')

# TPOY-FEx: remove the upstream product/version label from the game runtime log.
replace_once("android/app/src/main/java/dev/nxnative/android/GameActivity.java",
    'Native.note("nxnative " + BuildConfig.VERSION_NAME + " (" + BuildConfig.NX_COMMIT + "), host "',
    'Native.note("Super Smash Bros. Ultimate (" + BuildConfig.NX_COMMIT + "), host "')


# TPOY-FEx: remove the Peanuts/Banana and theme/layout preview XML resources requested
# for this launcher. Replace the few runtime references with the launcher's own PNG,
# and hide the theme/layout pickers whose preview artwork is being removed.
def tpoy_replace_resource_reference(path: str, old: str, new: str) -> None:
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    count = s.count(old)
    if count < 1:
        raise SystemExit(f"Expected resource reference in {path}: {old!r}")
    p.write_text(s.replace(old, new), encoding="utf-8")

for rel in (
    "android/app/src/peanuts/res/drawable/pil_layout_bottom.xml",
    "android/app/src/peanuts/res/drawable/pil_layout_right.xml",
    "android/app/src/peanuts/res/drawable/pil_layout_two.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_aurora.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_black.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_contours.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_custom.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_frost.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_gameart.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_glass.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_horizon.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_iridescent.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_mono.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_paper.xml",
    "android/app/src/peanuts/res/drawable/pn_icon_winter.xml",
):
    p = ROOT / rel
    if p.exists():
        p.unlink()

for rel in (
    "android/app/src/main/java/dev/peanuts/ui/PUi.java",
    "android/app/src/main/java/dev/nxnative/android/Ui.java",
    "android/app/src/main/java/dev/nxnative/android/MainActivity.java",
):
    tpoy_replace_resource_reference(rel, "R.drawable.ic_banana_happy", "R.drawable.ic_banana")

tpoy_replace_resource_reference(
    "android/app/src/main/java/dev/nxnative/android/BananaBackgroundView.java",
    "R.drawable.ic_banana", "R.drawable.ic_banana")
tpoy_replace_resource_reference(
    "android/app/src/main/java/dev/peanuts/ui/ThemePage.java",
    "R.drawable.ic_banana", "R.drawable.ic_banana")

for rel in (
    "android/app/src/main/res/drawable/ic_launcher_foreground.xml",
    "android/app/src/main/res/drawable/ic_launcher_monochrome.xml",
    "android/app/src/peanuts/res/drawable/ic_launcher_foreground.xml",
    "android/app/src/peanuts/res/drawable/ic_launcher_monochrome.xml",
):
    p = ROOT / rel
    if p.exists():
        s = p.read_text(encoding="utf-8")
        s = s.replace("@drawable/ic_banana_happy_mono", "@drawable/ic_banana")
        s = s.replace("@drawable/ic_banana_happy", "@drawable/ic_banana")
        p.write_text(s, encoding="utf-8")

# Only Classic remains selectable; all themed marks depended on the removed pn_icon_*.xml.
tpoy_replace_resource_reference(
    "android/app/src/main/java/dev/peanuts/ui/Themes.java",
    "public static final String[] ALL = {CLASSIC, BLACK, AURORA, CONTOURS, HORIZON, PAPER, MONO, FROST, IRIDESCENT, GLASS, GAMEART, CUSTOM};",
    "public static final String[] ALL = {CLASSIC};")
tpoy_replace_resource_reference(
    "android/app/src/main/java/dev/peanuts/ui/Themes.java",
    "static final String[] LIMITED = {WINTER};",
    "static final String[] LIMITED = {};")

# Remove the first-run layout-preview question; its three pil_layout_*.xml previews are gone.
tpoy_replace_resource_reference(
    "android/app/src/main/java/dev/peanuts/ui/Library.java",
    "        box.post(() -> LayoutChoice.offer(a));   // how the in-game menus look, asked at the app's start until it is picked (twice at most)\n",
    "")

# PackService lives in the ondevice source set and also used the removed Banana
# monochrome drawable for notification icons. Use the launcher's own PNG instead.
tpoy_replace_resource_reference(
    "android/app/src/ondevice/java/dev/nxnative/android/PackService.java",
    "R.drawable.ic_banana_mono",
    "R.drawable.tpoy_app_icon")
# Keep the same app artwork on game-running and build/mod progress notifications.
# These classes live outside the Android namespace package, so import the generated R.
for _tpoy_notification_file in (
    "android/app/src/main/java/dev/peanuts/GameHold.java",
    "android/app/src/main/java/dev/peanuts/mods/ModImportHold.java",
    "android/app/src/main/java/dev/peanuts/build/ModBuildService.java",
    "android/app/src/main/java/dev/peanuts/build/BuildService.java",
):
    _tpoy_notification_path = ROOT / _tpoy_notification_file
    if _tpoy_notification_path.is_file():
        _tpoy_notification_text = _tpoy_notification_path.read_text(encoding="utf-8")
        _tpoy_notification_text = _tpoy_notification_text.replace(
            "android.R.drawable.ic_media_play", "R.drawable.tpoy_app_icon")
        _tpoy_notification_text = _tpoy_notification_text.replace(
            "android.R.drawable.stat_sys_download", "R.drawable.tpoy_app_icon")
        _tpoy_notification_text = _tpoy_notification_text.replace(
            "R.drawable.tpoy_app_icon_done", "R.drawable.tpoy_app_icon")
        if "import dev.nxnative.android.R;" not in _tpoy_notification_text:
            _tpoy_notification_text = _tpoy_notification_text.replace(
                _tpoy_notification_text.splitlines()[0],
                _tpoy_notification_text.splitlines()[0] + "\n\nimport dev.nxnative.android.R;", 1)
        _tpoy_notification_path.write_text(_tpoy_notification_text, encoding="utf-8")


# TPOY-FEx: remove the inherited Peanuts launcher PNGs from every mipmap density.
# The app icon now uses the upstream Peanuts Native banana drawable; no Sparking! ZERO artwork is bundled.
import re as _tpoy_re
for _mipmap in (ROOT / "android/app/src").glob("*/res/mipmap-*"):
    if not _mipmap.is_dir():
        continue
    for _icon in ("ic_launcher.png", "ic_launcher_round.png",
                  "ic_launcher.webp", "ic_launcher_round.webp",
                  "ic_launcher.xml", "ic_launcher_round.xml"):
        _candidate = _mipmap / _icon
        if _candidate.exists():
            _candidate.unlink()

_tpoy_manifest = ROOT / "android/app/src/main/AndroidManifest.xml"
_tpoy_manifest_text = _tpoy_manifest.read_text(encoding="utf-8")
_tpoy_manifest_text = _tpoy_re.sub(
    r'(android:(?:roundIcon|icon)=")[^"]+"',
    r'\g<1>@drawable/tpoy_app_icon"',
    _tpoy_manifest_text)
_tpoy_manifest.write_text(_tpoy_manifest_text, encoding="utf-8")

# TPOY-FEx: compact black/yellow save-restore confirmation.
# Patch only the confirmation UI; keep the original backup, lock and restore callback intact.
save_ui = ROOT / "android/app/src/main/java/dev/nxnative/android/SaveUi.java"
save_text = save_ui.read_text(encoding="utf-8")
old_restore_prompt = """        Ui.confirmDanger(a, "Restore " + UserSaves.saveOf(a, g, "save") + "?", UserSaves.yours(a, g) + " is replaced with " + what + ". It is backed up first (checked), so Restore "   // PEANUTS: whose
                + "saves… can undo this. No backup is deleted." + UserSaves.restoreNote(a, g, from) + "\\n\\nSave: " + save + "\\nBackup of it: " + new File(to, st + SaveStore.BEFORE_RESTORE),   // PEANUTS: restoreNote
                "Restore", () -> {"""
new_restore_prompt = """        dev.peanuts.ui.Sheet restoreDialog = new dev.peanuts.ui.Sheet(a).setTitle("Save")
                .setNegativeButton("Cancelar", null)
                .setPositiveButton(tpoyInstall ? "Instalar" : "Continuar", (dialog, which) -> {"""
if save_text.count(old_restore_prompt) != 1:
    raise SystemExit("Expected exactly one original save restore prompt; refusing to alter restore logic.")
save_text = save_text.replace(old_restore_prompt, new_restore_prompt, 1)
old_restore_end = """                });
    }
}"""
new_restore_end = """                });
        android.app.AlertDialog shown = restoreDialog.create();
        shown.show();
        styleRestoreDialog(shown);
    }

    private static void styleRestoreDialog(android.app.AlertDialog dialog) {
        android.view.Window window = dialog.getWindow();
        if (window != null) {
            window.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0xFF000000));
            window.getDecorView().setBackgroundColor(0xFF000000);
        }
        yellowRestoreText(window == null ? null : window.getDecorView());
        for (int which : new int[] {android.app.AlertDialog.BUTTON_POSITIVE, android.app.AlertDialog.BUTTON_NEGATIVE}) {
            android.widget.Button button = dialog.getButton(which);
            if (button != null) button.setTextColor(0xFFFFD84D);
        }
    }

    private static void yellowRestoreText(android.view.View view) {
        if (view == null) return;
        if (view instanceof android.widget.TextView) {
            ((android.widget.TextView) view).setTextColor(0xFFFFD84D);
        }
        if (view instanceof android.view.ViewGroup) {
            android.view.ViewGroup group = (android.view.ViewGroup) view;
            group.setBackgroundColor(0xFF000000);
            for (int i = 0; i < group.getChildCount(); i++) yellowRestoreText(group.getChildAt(i));
        }
    }
}"""
if save_text.count(old_restore_end) != 1:
    raise SystemExit("Expected exactly one end of restore confirmation method; refusing unsafe patch.")
save_text = save_text.replace(old_restore_end, new_restore_end, 1)
save_ui.write_text(save_text, encoding="utf-8")


# TPOY-FEx: use Peanuts Native's live graphics-scale API for 1080p/720p/540p.
# Remove only the separate Resolution menu entry; leave the 1x/0.75x implementation untouched.
game_activity = ROOT / "android/app/src/main/java/dev/nxnative/android/GameActivity.java"
game_source = game_activity.read_text(encoding="utf-8")
old_choices = """            String[] choices = {"Modo de consola", "Pantalla", "Modificar controles",
                    "Overlay FPS: " + (tpoyPrefs.getBoolean("tpoy_runtime_fps", true) ? "Ocultar" : "Mostrar"),
                    "Transparencia de controles",
                    controls.getVisibility() == View.VISIBLE ? "Ocultar controles" : "Mostrar controles",
                    "Shader", "Resolución", "Import Save"};"""
new_choices = """            String[] choices = {"Modo de consola", "Pantalla", "Modificar controles",
                    "Overlay FPS: " + (tpoyPrefs.getBoolean("tpoy_runtime_fps", true) ? "Ocultar" : "Mostrar"),
                    "Transparencia de controles",
                    controls.getVisibility() == View.VISIBLE ? "Ocultar controles" : "Mostrar controles",
                    "Shader", "Import Save"};"""
if game_source.count(old_choices) != 1:
    raise SystemExit("Expected exactly one TPOY T-menu list before removing Resolution.")
game_source = game_source.replace(old_choices, new_choices, 1)

old_live_mode = """                                        // 540p = handheld 720p × native 0.75 render scale (960×540 at 16:9).
                                        ScreenMode.set(this, titleId(), selected == 0 ? 0 : 1);
                                        ResScale.set(this, titleId(), selected == 2 ? 3 : 4);
                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();"""
new_live_mode = """                                        // Peanuts Native live host API: scale 0/1/2, operation mode 0 handheld / 1 console.
                                        // Super Smash Bros. Ultimate still needs on-device verification that it reacts to these SDK notifications.
                                        int liveScale = selected == 0 ? 1 : selected == 1 ? 0 : 2;
                                        int liveMode = selected == 0 ? 1 : 0;
                                        if (!Native.graphicsModeSet(liveScale, liveMode)) {
                                            Toast.makeText(this, "El motor no pudo aplicar el cambio en esta sesión.", Toast.LENGTH_LONG).show();
                                            return;
                                        }
                                        // Persist the equivalent startup preferences as a fallback for the next launch.
                                        ScreenMode.set(this, titleId(), selected == 0 ? 0 : 1);
                                        ResScale.set(this, titleId(), selected == 2 ? 3 : 4);
                                        d.dismiss();
                                        Toast.makeText(this, selected == 0 ? "Modo 1080p enviado al motor" : selected == 1 ? "Modo 720p enviado al motor" : "Modo 540p enviado al motor", Toast.LENGTH_SHORT).show();"""
if game_source.count(old_live_mode) != 1:
    raise SystemExit("Expected exactly one current 1080p/720p/540p mode block.")
game_source = game_source.replace(old_live_mode, new_live_mode, 1)

old_resolution_branch = """                        } else if (which == 7) {
                            String[] scales = {"1x", "0.75x"};
                            int selectedScale = dev.nxnative.android.ResScale.quarters(this, titleId()) == 3 ? 1 : 0;
                            new dev.peanuts.ui.Sheet(this).setTitle("Resolución")
                                    .setSingleChoiceItems(scales, selectedScale, (d, selected) -> {
                                        dev.nxnative.android.ResScale.set(this, titleId(), selected == 0 ? 4 : 3);
                                        getSharedPreferences("launcher", MODE_PRIVATE | MODE_MULTI_PROCESS)
                                                .edit().putBoolean("tpoy_restart_after_shader", true).commit();
                                        d.dismiss();
                                        end();
                                    }).setNegativeButton("Cancelar", null).show();
                        } else if (which == 8) {"""
new_resolution_branch = """                        } else if (which == 7) {"""
if game_source.count(old_resolution_branch) != 1:
    raise SystemExit("Expected exactly one separate Resolution menu branch before removing it.")
game_source = game_source.replace(old_resolution_branch, new_resolution_branch, 1)
game_activity.write_text(game_source, encoding="utf-8")
# TPOY-FEx: verified streaming copy for large mod trees on Android/FUSE.
mod_importer = ROOT / "android/app/src/main/java/dev/peanuts/mods/ModImporter.java"
mod_importer_source = mod_importer.read_text(encoding="utf-8")
copy_start = mod_importer_source.index("    private static void copyTree(File src, File dst, Progress progress) throws IOException {")
copy_end = mod_importer_source.index("\n    /** {@link #copyTree}", copy_start)
new_copy_tree = """    private static void copyTree(File src, File dst, Progress progress) throws IOException {
        long total = estimateSize(src);
        long[] done = {0};
        copyTreeFiles(src, dst, progress, total, done);
        if (done[0] != total) throw new IOException("Incomplete mod copy: copied " + done[0] + " of " + total + " bytes.");
    }

    /** Android/FUSE-safe recursive copy with streamed large files and byte-count verification. */
    private static void copyTreeFiles(File src, File dst, Progress progress, long total, long[] done) throws IOException {
        if (src.isDirectory()) {
            if (!dst.exists() && !dst.mkdirs()) throw new IOException("Could not create mod folder: " + dst);
            File[] children = src.listFiles();
            if (children == null) throw new IOException("Could not read mod folder: " + src);
            for (File child : children) copyTreeFiles(child, new File(dst, child.getName()), progress, total, done);
            return;
        }
        if (!src.isFile()) throw new IOException("Unreadable mod file: " + src);
        long expected = src.length(), copied = 0;
        File parent = dst.getParentFile();
        if (parent != null && !parent.isDirectory() && !parent.mkdirs()) throw new IOException("Could not create folder: " + parent);
        try (java.io.InputStream in = new java.io.BufferedInputStream(new java.io.FileInputStream(src));
             java.io.OutputStream out = new java.io.BufferedOutputStream(new java.io.FileOutputStream(dst))) {
            byte[] buffer = new byte[1024 * 1024];
            int n;
            while ((n = in.read(buffer)) != -1) {
                out.write(buffer, 0, n);
                copied += n;
                done[0] += n;
            }
        }
        if (copied != expected) throw new IOException("Incomplete file copy for " + src.getName() + ": " + copied + " of " + expected + " bytes.");
        progress.onProgress(done[0], total, src.getName());
    }"""
mod_importer_source = mod_importer_source[:copy_start] + new_copy_tree + mod_importer_source[copy_end:]
mod_importer.write_text(mod_importer_source, encoding="utf-8")

