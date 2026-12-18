#!/usr/bin/env python3
"""Apply DRAGON BALL Sparking! ZERO launcher branding to the pinned Peanuts Native engine."""
from pathlib import Path
import shutil

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "engine" / "peanuts-native"
brand_asset = REPO / "assets" / "dragon_ball_sparking_zero.png"
brand_target = ROOT / "android/app/src/main/res/drawable-nodpi/dragon_ball_sparking_zero.png"
background_asset = REPO / "assets" / "tpoy_home_background.png"
background_target = ROOT / "android/app/src/main/res/drawable-nodpi/tpoy_home_background.png"
loading_video_asset = REPO / "assets" / "tpoy_loading_background.mp4"
loading_video_target = ROOT / "android/app/src/main/res/raw/tpoy_loading_background.mp4"
if not brand_asset.is_file():
    raise SystemExit(f"Missing launcher logo asset: {brand_asset}")
if not background_asset.is_file():
    raise SystemExit(f"Missing launcher background asset: {background_asset}")
brand_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(brand_asset, brand_target)
shutil.copy2(background_asset, background_target)
if not loading_video_asset.is_file():
    raise SystemExit(f"Missing loading background video: {loading_video_asset}")
loading_video_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(loading_video_asset, loading_video_target)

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

# Give this game app its own explicit Android package ID; keep the engine namespace intact.
replace_once("android/app/build.gradle",
    '        applicationId nxApp ? "dev.nxnative.android.$nxAppId" : \'dev.nxnative.android\'   // PEANUTS: nxAppId',
    '        applicationId providers.gradleProperty("nxApplicationId").getOrElse(nxApp ? "dev.nxnative.android.$nxAppId" : \'dev.nxnative.android\')')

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
            private final android.graphics.Rect src = new android.graphics.Rect();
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
        android.graphics.drawable.ColorDrawable homeShade = new android.graphics.drawable.ColorDrawable(0x55000812);
        content.setBackground(new android.graphics.drawable.LayerDrawable(
                new android.graphics.drawable.Drawable[] {homeImage, homeShade}));
        content.setPadding(dp(18), dp(26), dp(18), dp(24));
        android.widget.ImageView brand = new android.widget.ImageView(this);
        brand.setImageResource(R.drawable.dragon_ball_sparking_zero);
        brand.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        brand.setAdjustViewBounds(true);
        LinearLayout.LayoutParams brandLp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(170));
        brandLp.bottomMargin = dp(18);
        content.addView(brand, brandLp);
        Ondevice.attach(this, content, content.getChildCount());

        homeAction(content, "🔑   ProdKey", () -> dev.peanuts.ui.LibrarySettings.pickKeys(this));
        homeAction(content, "⚙️   Driver", () -> dev.peanuts.ui.DriverActivity.open(this));
        homeAction(content, "📁   Firmware", () -> dev.peanuts.ui.LibrarySettings.pickFirmware(this));
        homeAction(content, "🎮   Game", this::addGame);

        tpoyPlayButton = new Button(this);
        tpoyPlayButton.setText("JUGAR");
        tpoyPlayButton.setAllCaps(false);
        tpoyPlayButton.setTextSize(23);
        tpoyPlayButton.setTypeface(null, android.graphics.Typeface.BOLD);
        tpoyPlayButton.setTextColor(0xFFFFE7A0);
        tpoyPlayButton.setShadowLayer(dp(8), 0, 0, 0xFFFFB300);
        tpoyPlayButton.setOnClickListener(v -> dev.peanuts.ui.Library.playLatestReady(this));
        styleTPOYHomeButton(tpoyPlayButton, true);
        LinearLayout.LayoutParams playLp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(76));
        playLp.topMargin = dp(34);
        content.addView(tpoyPlayButton, playLp);
        refreshTpoyPlayButton();
        dev.peanuts.ui.Library.setTPOYBuildReadyListener(() -> runOnUiThread(this::refreshTpoyPlayButton));

        gameBox = new LinearLayout(this);
        gameBox.setOrientation(LinearLayout.VERTICAL);
        gameBox.setVisibility(View.GONE);
        content.addView(gameBox, new LinearLayout.LayoutParams(0, 0));
        refresh();
    }"""
replace_once(main, old_home, new_home)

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

""")insert_once(lib_settings, "    static void pickFirmwareSource(Activity a) {", "    public static void pickFirmware(Activity a) { pickFirmwareSource(a); }\n\n")
insert_once(library, "    static void buildAll(Activity a) {", "    public static void buildAllFromLauncher(Activity a) { buildAll(a); }\n\n")
insert_once(library,
    "    private static Build build;",
    """    private static final String TPOY_ONLY_TITLE_ID = "010035F022078000";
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
                // TPOY-FEx: wait for the user to tap Jugar; do not auto-launch.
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
                        new String[] {"Folder", ".nup"}) {
                    @Override public android.view.View getView(int position, android.view.View convertView, android.view.ViewGroup parent) {
                        android.widget.TextView item = (android.widget.TextView) super.getView(position, convertView, parent);
                        item.setTextColor(0xFFFFD54F);
                        item.setBackgroundColor(android.graphics.Color.BLACK);
                        item.setPadding(48, 32, 32, 32);
                        return item;
                    }
                }, (d, w) -> {
                    if (w == 0) { dev.peanuts.ui.Toasts.makeText(this, "Selecciona la carpeta del juego", Toast.LENGTH_LONG).show(); GameCopy.pickTree(this); }
                    else if (w == 1) pickNupHere();
                })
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
        LinearLayout files = PUi.add(content, PUi.listCard(this), 8);\n        List<File> zips = new ArrayList<>();        try { zips = DriverPort.zips(this); } catch (ReflectiveOperationException | RuntimeException e) { Log.w(TAG, "driver zips: " + e); }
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
replace_once(strings, "<resources>", '<resources>\n    <string name="app_name">DRAGON BALL Sparking! ZERO</string>')

# TPOY-FEx: keep the launcher icon as one PNG in a single mipmap resource folder.
# The in-app logo remains in drawable-nodpi; Android resolves the manifest icon via mipmap.
mipmap_icon_dir = ROOT / "android/app/src/main/res/mipmap-nodpi"
mipmap_icon_dir.mkdir(parents=True, exist_ok=True)
shutil.copy2(brand_asset, mipmap_icon_dir / "ic_launcher.png")
for mipmap_dir in (ROOT / "android/app/src/main/res").glob("mipmap*"):
    if mipmap_dir.is_dir() and mipmap_dir != mipmap_icon_dir:
        shutil.rmtree(mipmap_dir)

# Keep the dialog background used by values.xml before removing the default drawable folder.
# drawable-nodpi-v4 is intentionally preserved and is a valid @drawable resource qualifier.
drawable_dir = ROOT / "android/app/src/main/res/drawable"
dialog_source = drawable_dir / "bn_dialog_bg.xml"
dialog_target_dir = ROOT / "android/app/src/main/res/drawable-nodpi-v4"
dialog_target_dir.mkdir(parents=True, exist_ok=True)
if dialog_source.is_file():
    shutil.copy2(dialog_source, dialog_target_dir / "bn_dialog_bg.xml")
else:
    raise SystemExit("Required Peanuts Native resource missing: res/drawable/bn_dialog_bg.xml")

# TPOY-FEx: remove the default res/drawable directory after preserving the referenced dialog.
# Keep drawable-nodpi-v4 and all other qualified resource directories untouched.
if drawable_dir.is_dir():
    shutil.rmtree(drawable_dir)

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
    """    private void homeAction(LinearLayout content, String label, Runnable action) {
        Button button = new Button(this);
        button.setText(label);
        button.setAllCaps(false);
        button.setTextColor(0xFFF4F8FF);
        button.setTextSize(19);
        button.setTypeface(null, android.graphics.Typeface.BOLD);
        button.setShadowLayer(dp(5), 0, 0, 0xFF00D9FF);
        styleTPOYHomeButton(button, false);
        button.setOnClickListener(v -> action.run());
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(74));
        lp.topMargin = dp(18);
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
        states.addState(new int[] {android.R.attr.state_pressed}, pressed);        states.addState(new int[] {android.R.attr.state_focused}, pressed);
        states.addState(new int[] {}, normal);        android.graphics.drawable.RippleDrawable ripple = new android.graphics.drawable.RippleDrawable(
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
replace_once(manifest, 'android:icon="@mipmap/ic_launcher"', 'android:icon="@mipmap/ic_launcher"')
replace_once(manifest, 'android:roundIcon="@mipmap/ic_launcher_round"', 'android:roundIcon="@mipmap/ic_launcher"')
# Create the bubble mascot as a native vector asset (no external runtime dependency).
bubble = ROOT / "android/app/src/main/res/drawable-nodpi-v4/tpoy_bubble.xml"
bubble.parent.mkdir(parents=True, exist_ok=True)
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

# TPOY-FEx: no foreground XML is required; keep the app icon in mipmap only.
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

        // Measure the video surface to the full parent bounds. The stock VideoView
        // may keep the source video's 16:9 dimensions on ultrawide phone screens,
        // leaving an unused black strip at the side.
        android.widget.VideoView video = new android.widget.VideoView(a) {
            @Override protected void onMeasure(int widthMeasureSpec, int heightMeasureSpec) {
                int width = android.view.View.MeasureSpec.getSize(widthMeasureSpec);
                int height = android.view.View.MeasureSpec.getSize(heightMeasureSpec);
                setMeasuredDimension(width, height);
            }
        };
        video.setVideoURI(android.net.Uri.parse("android.resource://" + a.getPackageName() + "/" + R.raw.tpoy_loading_background));
        video.setOnPreparedListener(mp -> {
            mp.setLooping(true);
            mp.setVolume(0f, 0f);